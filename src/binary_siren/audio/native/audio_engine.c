#include <stdint.h>
#include <string.h>
#include <windows.h>

#define MINIAUDIO_IMPLEMENTATION
#include "miniaudio.h"

#define BS_API __declspec(dllexport)

#define BS_OK                 0
#define BS_INVALID_ARGUMENT   1
#define BS_NOT_INITIALIZED    2
#define BS_CONTEXT_ERROR      3
#define BS_ENUMERATION_ERROR  4
#define BS_CAPTURE_RUNNING    5
#define BS_CAPTURE_ERROR      6

#define BS_DEVICE_CAPTURE     1
#define BS_DEVICE_PLAYBACK    2
#define BS_DEVICE_NAME_LENGTH 256
#define BS_MAX_CAPTURE_DEVICES 256
#define BS_RING_CAPACITY      262144
#define BS_RING_MASK          (BS_RING_CAPACITY - 1)

typedef struct
{
    uint32_t struct_size;
    uint32_t direction;
    uint32_t index;
    uint32_t max_channels;
    uint32_t is_default;
    char name[BS_DEVICE_NAME_LENGTH];
} BS_AudioDeviceInfo;

/* Context and device objects must remain at stable addresses. */
static ma_context g_context;
static ma_device g_capture_device;
static ma_device_id g_capture_ids[BS_MAX_CAPTURE_DEVICES];

static ma_device_info* g_playback_devices;
static ma_device_info* g_capture_devices;
static ma_uint32 g_playback_count;
static ma_uint32 g_capture_count;

static int g_initialized;
static int g_capture_initialized;
static int g_capture_running;

static float g_ring[BS_RING_CAPACITY];
static volatile LONG64 g_write_index;
static volatile LONG64 g_read_index;
static volatile LONG64 g_dropped_samples;

BS_API int32_t binary_siren_audio_refresh_devices(void);

static LONG64 atomic_read(volatile LONG64* value)
{
    return InterlockedCompareExchange64(value, 0, 0);
}

static void capture_callback(
    ma_device* device,
    void* output,
    const void* input,
    ma_uint32 frame_count
)
{
    (void)device;
    (void)output;

    if (input == NULL)
        return;

    const float* samples = (const float*)input;
    LONG64 write = atomic_read(&g_write_index);
    LONG64 read = atomic_read(&g_read_index);

    for (ma_uint32 i = 0; i < frame_count; ++i)
    {
        if (write - read >= BS_RING_CAPACITY)
        {
            InterlockedIncrement64(&g_dropped_samples);
            continue;
        }

        g_ring[(uint64_t)write & BS_RING_MASK] = samples[i];
        ++write;
    }

    InterlockedExchange64(&g_write_index, write);
}

BS_API uint32_t binary_siren_audio_abi_version(void)
{
    return 2;
}

BS_API int32_t binary_siren_audio_initialize(void)
{
    if (g_initialized)
        return BS_OK;

    const ma_backend backends[] = {
        ma_backend_wasapi
    };

    ma_result result = ma_context_init(
        backends, 1, NULL, &g_context
    );

    if (result != MA_SUCCESS)
        return BS_CONTEXT_ERROR;

    g_initialized = 1;

    int32_t status = binary_siren_audio_refresh_devices();

    if (status != BS_OK)
    {
        ma_context_uninit(&g_context);
        g_initialized = 0;
    }

    return status;
}

BS_API int32_t binary_siren_audio_refresh_devices(void)
{
    if (!g_initialized)
        return BS_NOT_INITIALIZED;

    if (g_capture_running)
        return BS_CAPTURE_RUNNING;

    ma_device_info* playback = NULL;
    ma_device_info* capture = NULL;
    ma_uint32 playback_count = 0;
    ma_uint32 capture_count = 0;

    ma_result result = ma_context_get_devices(
        &g_context,
        &playback,
        &playback_count,
        &capture,
        &capture_count
    );

    if (result != MA_SUCCESS)
        return BS_ENUMERATION_ERROR;

    if (capture_count > BS_MAX_CAPTURE_DEVICES)
        return BS_ENUMERATION_ERROR;

    g_playback_devices = playback;
    g_capture_devices = capture;
    g_playback_count = playback_count;
    g_capture_count = capture_count;

    for (ma_uint32 i = 0; i < capture_count; ++i)
        g_capture_ids[i] = capture[i].id;

    return BS_OK;
}

BS_API int32_t binary_siren_audio_device_count(uint32_t direction)
{
    if (!g_initialized)
        return -1;

    if (direction == BS_DEVICE_CAPTURE)
        return (int32_t)g_capture_count;

    if (direction == BS_DEVICE_PLAYBACK)
        return (int32_t)g_playback_count;

    return -1;
}

BS_API int32_t binary_siren_audio_device_get(
    uint32_t direction,
    uint32_t index,
    BS_AudioDeviceInfo* output
)
{
    if (!g_initialized)
        return BS_NOT_INITIALIZED;

    if (output == NULL ||
        output->struct_size < sizeof(BS_AudioDeviceInfo))
        return BS_INVALID_ARGUMENT;

    const ma_device_info* device = NULL;

    if (direction == BS_DEVICE_CAPTURE)
    {
        if (index >= g_capture_count)
            return BS_INVALID_ARGUMENT;

        device = &g_capture_devices[index];
    }
    else if (direction == BS_DEVICE_PLAYBACK)
    {
        if (index >= g_playback_count)
            return BS_INVALID_ARGUMENT;

        device = &g_playback_devices[index];
    }
    else
    {
        return BS_INVALID_ARGUMENT;
    }

    memset(output, 0, sizeof(*output));

    output->struct_size = sizeof(*output);
    output->direction = direction;
    output->index = index;
    output->is_default = device->isDefault ? 1u : 0u;

    for (ma_uint32 i = 0; i < device->nativeDataFormatCount; ++i)
    {
        ma_uint32 channels = device->nativeDataFormats[i].channels;

        if (channels > output->max_channels)
            output->max_channels = channels;
    }

    memcpy(output->name, device->name, BS_DEVICE_NAME_LENGTH - 1);
    output->name[BS_DEVICE_NAME_LENGTH - 1] = '\0';

    return BS_OK;
}

BS_API int32_t binary_siren_audio_capture_start(
    uint32_t device_index,
    uint32_t sample_rate
)
{
    if (!g_initialized)
        return BS_NOT_INITIALIZED;

    if (g_capture_running || g_capture_initialized)
        return BS_CAPTURE_RUNNING;

    if (device_index >= g_capture_count ||
        (sample_rate != 44100 && sample_rate != 48000))
        return BS_INVALID_ARGUMENT;

    InterlockedExchange64(&g_write_index, 0);
    InterlockedExchange64(&g_read_index, 0);
    InterlockedExchange64(&g_dropped_samples, 0);

    ma_device_config config =
        ma_device_config_init(ma_device_type_capture);

    config.capture.pDeviceID = &g_capture_ids[device_index];
    config.capture.format = ma_format_f32;
    config.capture.channels = 1;
    config.sampleRate = sample_rate;
    config.dataCallback = capture_callback;

    ma_result result = ma_device_init(
        &g_context, &config, &g_capture_device
    );

    if (result != MA_SUCCESS)
        return BS_CAPTURE_ERROR;

    g_capture_initialized = 1;

    result = ma_device_start(&g_capture_device);

    if (result != MA_SUCCESS)
    {
        ma_device_uninit(&g_capture_device);
        g_capture_initialized = 0;
        return BS_CAPTURE_ERROR;
    }

    g_capture_running = 1;
    return BS_OK;
}

BS_API int32_t binary_siren_audio_capture_available(void)
{
    if (!g_capture_running)
        return -1;

    LONG64 write = atomic_read(&g_write_index);
    LONG64 read = atomic_read(&g_read_index);

    return (int32_t)(write - read);
}

BS_API int32_t binary_siren_audio_capture_read(
    float* output,
    uint32_t capacity
)
{
    if (!g_capture_running)
        return BS_CAPTURE_ERROR;

    if (output == NULL && capacity != 0)
        return BS_INVALID_ARGUMENT;

    LONG64 read = atomic_read(&g_read_index);
    LONG64 write = atomic_read(&g_write_index);

    uint32_t count = (uint32_t)(write - read);

    if (count > capacity)
        count = capacity;

    for (uint32_t i = 0; i < count; ++i)
        output[i] = g_ring[(uint64_t)(read + i) & BS_RING_MASK];

    InterlockedExchange64(&g_read_index, read + count);

    return (int32_t)count;
}

BS_API int64_t binary_siren_audio_capture_dropped(void)
{
    return atomic_read(&g_dropped_samples);
}

BS_API int32_t binary_siren_audio_capture_stop(void)
{
    if (!g_capture_initialized)
        return BS_OK;

    ma_device_uninit(&g_capture_device);

    g_capture_initialized = 0;
    g_capture_running = 0;

    return BS_OK;
}

BS_API int32_t binary_siren_audio_shutdown(void)
{
    if (!g_initialized)
        return BS_OK;

    binary_siren_audio_capture_stop();
    ma_context_uninit(&g_context);

    g_initialized = 0;
    g_playback_devices = NULL;
    g_capture_devices = NULL;
    g_playback_count = 0;
    g_capture_count = 0;

    return BS_OK;
}
