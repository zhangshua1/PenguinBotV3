// PenguinBot V3 — BLE GATT Client Service
import { BleManager, Device, Characteristic } from 'react-native-ble-plx';

const SERVICE_UUID    = '4fafc201-1fb5-459e-8fcc-c5c9c331914b';
const TELEMETRY_UUID  = 'beb5483e-36e1-4688-b7f5-ea07361b26a8';
const COMMAND_UUID    = 'beb5483e-36e1-4688-b7f5-ea07361b26a9';
const EVENT_UUID      = 'beb5483e-36e1-4688-b7f5-ea07361b26aa';
const OTA_UUID        = 'beb5483e-36e1-4688-b7f5-ea07361b26ab';

export interface TelemetryPacket {
  angle: number;
  angular_velocity: number;
  motor_l_pwm: number;
  motor_r_pwm: number;
  battery_v: number;
  battery_pct: number;
  wifi_rssi: number;
  free_heap: number;
  uptime_s: number;
  tof_dist_l?: number;
  tof_dist_r?: number;
  tof_edge_state?: number;
  dock_state?: number;
  dock_voltage?: number;
  ble_connected?: boolean;
  touch_gesture?: number;
  wake_enabled?: boolean;
  wake_confidence?: number;
  conv_state?: number;
  last_reply?: string;
  pid_angle?: { kp: number; ki: number; kd: number };
  pid_rate?: { kp: number; ki: number; kd: number };
}

export interface BotEvent {
  event: string;
  [key: string]: unknown;
}

export interface Command {
  cmd: string;
  params?: Record<string, unknown>;
}

type TelemetryCallback = (data: TelemetryPacket) => void;
type EventCallback = (evt: BotEvent) => void;

class BLEService {
  private manager: BleManager;
  private device: Device | null = null;
  private cmdChar: Characteristic | null = null;
  private telemCB: TelemetryCallback | null = null;
  private eventCB: EventCallback | null = null;
  private scanSub: { remove: () => void } | null = null;

  constructor() {
    this.manager = new BleManager();
  }

  // ---- Device Discovery ----

  async scan(timeoutSec: number = 10): Promise<Device[]> {
    const devices: Device[] = [];
    return new Promise((resolve, reject) => {
      this.manager.startDeviceScan(
        null,
        { allowDuplicates: false },
        (error, device) => {
          if (error) { reject(error); return; }
          if (device && device.name?.startsWith('PenguinBot')) {
            devices.push(device);
          }
        }
      );
      setTimeout(() => {
        this.manager.stopDeviceScan();
        resolve(devices);
      }, timeoutSec * 1000);
    });
  }

  async connect(deviceId: string): Promise<void> {
    this.device = await this.manager.connectToDevice(deviceId, {
      autoConnect: false,
      requestMTU: 185,
    });
    await this.device.discoverAllServicesAndCharacteristics();

    const services = await this.device.services();
    for (const svc of services) {
      if (svc.uuid.toLowerCase() !== SERVICE_UUID) continue;
      const chars = await svc.characteristics();
      for (const ch of chars) {
        const uuid = ch.uuid.toLowerCase();
        if (uuid === COMMAND_UUID) {
          this.cmdChar = ch;
        } else if (uuid === TELEMETRY_UUID) {
          ch.monitor((err, c) => {
            if (err || !c?.value) return;
            try {
              const data = JSON.parse(
                Buffer.from(c.value, 'base64').toString('utf-8')
              ) as TelemetryPacket;
              this.telemCB?.(data);
            } catch { /* decode error — skip */ }
          });
        } else if (uuid === EVENT_UUID) {
          ch.monitor((err, c) => {
            if (err || !c?.value) return;
            try {
              const evt = JSON.parse(
                Buffer.from(c.value, 'base64').toString('utf-8')
              ) as BotEvent;
              this.eventCB?.(evt);
            } catch { /* decode error — skip */ }
          });
        }
      }
    }
  }

  disconnect(): void {
    if (this.device) {
      this.manager.cancelDeviceConnection(this.device.id);
      this.device = null;
      this.cmdChar = null;
    }
  }

  isConnected(): boolean {
    return this.device !== null;
  }

  getDeviceId(): string | null {
    return this.device?.id ?? null;
  }

  getDeviceName(): string | null {
    return this.device?.name ?? null;
  }

  // ---- Data ----

  onTelemetry(cb: TelemetryCallback): void { this.telemCB = cb; }
  onEvent(cb: EventCallback): void { this.eventCB = cb; }

  async sendCommand(cmd: Command): Promise<void> {
    if (!this.cmdChar) throw new Error('Not connected');
    const payload = JSON.stringify(cmd);
    const b64 = Buffer.from(payload, 'utf-8').toString('base64');
    await this.cmdChar.writeWithoutResponse(b64);
  }

  async sendOTAChunk(chunk: Uint8Array, offset: number): Promise<void> {
    if (!this.device) throw new Error('Not connected');
    const chars = await this.device.characteristicsForService(SERVICE_UUID);
    const ota = chars.find(c => c.uuid.toLowerCase() === OTA_UUID);
    if (!ota) throw new Error('OTA characteristic not found');
    const header = new Uint8Array(4);
    new DataView(header.buffer).setUint32(0, offset, true);
    const packet = new Uint8Array([...header, ...chunk]);
    await ota.writeWithoutResponse(
      Buffer.from(packet).toString('base64')
    );
  }

  // ---- Cleanup ----

  destroy(): void {
    this.disconnect();
    this.manager.destroy();
  }
}

export const bleService = new BLEService();
