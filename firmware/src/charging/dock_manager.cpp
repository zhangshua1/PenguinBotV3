#include "dock_manager.h"
#include "../../config.h"
#include "../balance/balance_task.h"
#include "../sensors/ir_receiver.h"
#include "../system/battery_monitor.h"

bool DockManager::begin() {
    pinMode(PIN_BAT_ADC, INPUT);
    log_i("DockManager ready");
    return true;
}

void DockManager::_setState(DockState s) {
    if (s != _state) {
        log_i("Dock state: %d -> %d", (int)_state, (int)s);
        _state = s;
        _state_start_ms = millis();
    }
}

bool DockManager::autoDock() {
    if (_state != DockState::IDLE) return false;
    _retry_count = 0;
    _setState(DockState::SEARCHING);
    return true;
}

void DockManager::cancel() {
    BalanceTask::instance().stop();
    _setState(DockState::CANCELLED);
    delay(100);
    _setState(DockState::IDLE);
}

bool DockManager::_checkContactVoltage() {
    // Contact pins wired to ADC through voltage divider
    int raw = analogRead(PIN_BAT_ADC);
    _dock_voltage = raw * (3.3f / 4095.0f) * 2.0f; // divider ×2
    return _dock_voltage > DOCK_CONTACT_V_THRESH;
}

void DockManager::update() {
    switch (_state) {
        case DockState::IDLE:
            break;

        case DockState::SEARCHING: {
            // Rotate in place, scan for IR beacon
            BalanceTask::instance().move(0, 60 * _search_dir, 2000);

            IRReceiver::instance().update();
            if (IRReceiver::instance().dockBeaconDetected()) {
                _setState(DockState::APPROACHING);
                break;
            }

            // Timeout
            if (millis() - _state_start_ms > DOCK_ALIGN_TIMEOUT) {
                _retry_count++;
                if (_retry_count < 3) {
                    _search_dir *= -1;  // Reverse direction and retry
                    _state_start_ms = millis();
                } else {
                    log_w("Dock search failed after 3 retries");
                    _setState(DockState::ERROR);
                }
            }
            break;
        }

        case DockState::APPROACHING: {
            IRReceiver::instance().update();
            uint8_t sig = IRReceiver::instance().signalStrength();

            // Course correct based on IR signal
            float turn_correction = 0;
            if (sig < 50)  turn_correction = _search_dir * 20;  // Sweep to find
            if (sig > 200) turn_correction = 0;                  // On target

            BalanceTask::instance().move(DOCK_APPROACH_SPEED, turn_correction, 1000);

            // Check contact
            if (_checkContactVoltage()) {
                BalanceTask::instance().stop();
                _setState(DockState::DOCKING);
                break;
            }

            if (millis() - _state_start_ms > 15000) {
                BalanceTask::instance().stop();
                _setState(DockState::SEARCHING); // Retry
            }
            break;
        }

        case DockState::DOCKING: {
            // Verify stable contact for 1s
            if (!_checkContactVoltage()) {
                _setState(DockState::SEARCHING);
                break;
            }
            if (millis() - _state_start_ms > 1000) {
                _setState(DockState::CHARGING);
            }
            break;
        }

        case DockState::CHARGING: {
            if (!_checkContactVoltage()) {
                _setState(DockState::SEARCHING);
                break;
            }

            float bat_v = BatteryMonitor::instance().getVoltage();
            uint8_t bat_pct = BatteryMonitor::instance().getPercentage();

            // Temperature safety check (simplified)
            if (_dock_temp > 55.0f) {
                log_e("Dock overheat: %.1fC", _dock_temp);
                _setState(DockState::ERROR);
                break;
            }

            if (bat_pct >= 95 || bat_v >= BAT_FULL_V - 0.1f) {
                _setState(DockState::CHARGED);
            }
            break;
        }

        case DockState::CHARGED: {
            // Disengage: back away from dock
            BalanceTask::instance().move(-30, 0, 1500);
            _setState(DockState::IDLE);
            break;
        }

        case DockState::ERROR: {
            BalanceTask::instance().stop();
            delay(3000);
            _retry_count = 0;
            _setState(DockState::IDLE);
            break;
        }

        case DockState::CANCELLED:
            break;
    }
}
