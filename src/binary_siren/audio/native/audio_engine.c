#include <stdint.h>
#include <string.h>

#define MINIAUDIO_IMPLEMENTATION
#include "miniaudio.h"

#define BS_API __declspec(dllexport)

#define BS_OK                 0
#define BS_INVALID_ARGUMENT   1
#define BS_NOT_INITIALIZED    2
#define BS_CONTEXT_ERROR      3
#define BS_ENUMERATION_ERROR  4

#define BS_DEVICE_CAPTURE     1
#define BS_DEVICE_PLAYBACK    2

#define BS_DEVICE_NAME_LENGTH 256

typedef struct
{
    uint32_t struct_size;
    uint32_t direction;
    uint32_t index;
    uint32_t max_channels;
    uint32_t is_default;
    char name[BS_DEVICE_NAME_LENGTH];
} BS_AudioDeviceInfo;

/* The context must remain at a stable address. */
static ma_context g_context;
static ma_device_info* g_playback_devices;
static ma_device_info* g_capture_devices;
static ma_uint32 g_playback_count;
static ma_uint32 g_capture_count;
static int g_initialized;

BS_API int32_t binary_siren_audio_refresh_devices(void);

BS_API uint32_t binary_siren_audio_abi_version(void)
{
    return 1;
}

BS_API int32_t binary_siren_audio_initialize(void)
{
    if (g_initialized)
        return BS_OK;

    const ma_backend backends[] = {
        ma_backend_wasapi
    };

    ma_result result = ma_context_init(
        backends,
        1,
        NULL,
        &g_context
    );

    if (result != MA_SUCCESS)
        return BS_CONTEXT_ERROR;

    g_initialized = 1;

    int32_t status = binary_siren_audio_refresh_devices();

    if (status != BS_OK)
    {
        ma_context_uninit(&g_context);
        g_initialized = 0;
        g_playback_devices = NULL;
        g_capture_devices = NULL;
        g_playback_count = 0;
        g_capture_count = 0;
    }

    return status;
}

BS_API int32_t binary_siren_audio_refresh_devices(void)
{
    if (!g_initialized)
        return BS_NOT_INITIALIZED;

    ma_device_info* playback_devices = NULL;
    ma_device_info* capture_devices = NULL;
    ma_uint32 playback_count = 0;
    ma_uint32 capture_count = 0;

    ma_result result = ma_context_get_devices(
        &g_context,
        &playback_devices,
        &playback_count,
        &capture_devices,
        &capture_count
    );

    if (result != MA_SUCCESS)
        return BS_ENUMERATION_ERROR;

    /* These buffers are owned by miniaudio. Do not free them. */
    g_playback_devices = playback_devices;
    g_capture_devices = capture_devices;
    g_playback_count = playback_count;
    g_capture_count = capture_count;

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

    if (output == NULL || output->struct_size < sizeof(BS_AudioDeviceInfo))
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

    memcpy(
        output->name,
        device->name,
        BS_DEVICE_NAME_LENGTH - 1
    );

    output->name[BS_DEVICE_NAME_LENGTH - 1] = '\0';

    return BS_OK;
}

BS_API int32_t binary_siren_audio_shutdown(void)
{
    if (!g_initialized)
        return BS_OK;

    ma_context_uninit(&g_context);

    g_initialized = 0;
    g_playback_devices = NULL;
    g_capture_devices = NULL;
    g_playback_count = 0;
    g_capture_count = 0;

    return BS_OK;
}
