#include "vision_task.h"
#include "../../config.h"

bool VisionTask::begin() {
    if (!CameraDriver::instance().begin()) {
        log_w("Camera not available, vision disabled");
        return false;
    }
    log_i("VisionTask ready at 5Hz");
    return true;
}

void VisionTask::run() {
    if (_capture_pending && CameraDriver::instance().isReady()) {
        // Free previous frame
        if (_last_frame.data) {
            free(_last_frame.data);
            _last_frame.data = nullptr;
        }

        _last_frame = CameraDriver::instance().capture(_requested_res, CAM_JPEG_QUALITY);
        _capture_pending = false;

        if (_last_frame.data) {
            log_i("Photo captured: %ux%u, %u bytes", _last_frame.width, _last_frame.height, _last_frame.len);
        }
    }
}

bool VisionTask::requestCapture(uint16_t res) {
    if (_capture_pending) return false;
    _requested_res = (framesize_t)res;
    _capture_pending = true;
    return true;
}

CameraFrame* VisionTask::lastCapture() {
    return _last_frame.data ? &_last_frame : nullptr;
}
