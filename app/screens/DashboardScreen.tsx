// PenguinBot V3 — Dashboard Screen
import React, { useEffect } from 'react';
import {
  View, Text, StyleSheet, ScrollView, TouchableOpacity,
} from 'react-native';
import { useBotStore } from '../store';
import { bleService } from '../services/bleService';

const EXPR_EMOJI: Record<string, string> = {
  neutral: '😐', happy: '😊', sad: '😢', angry: '😠',
  surprised: '😮', wink: '😉', love: '❤️', sleep: '😴',
  confused: '😕', excited: '🤩',
};

export default function DashboardScreen() {
  const telem = useBotStore((s) => s.telemetry);
  const connected = useBotStore((s) => s.connected);

  useEffect(() => {
    bleService.onTelemetry((t) => useBotStore.getState().setTelemetry(t));
  }, []);

  const sendExpr = (name: string) => {
    bleService.sendCommand({ cmd: 'expression', params: { type: name } });
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Connection badge */}
      <View style={[styles.badge, connected ? styles.badgeOn : styles.badgeOff]}>
        <Text style={styles.badgeText}>
          {connected ? '已连接 ' + (useBotStore.getState().deviceName ?? '')
            : '未连接'}
        </Text>
      </View>

      {/* Attitude card */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>姿态</Text>
        <Text style={styles.bigValue}>
          {telem ? telem.angle.toFixed(1) + '°' : '--°'}
        </Text>
        <Text style={styles.subValue}>
          角速度 {telem?.angular_velocity.toFixed(2) ?? '--'} °/s
        </Text>
      </View>

      {/* Telemetry grid */}
      <View style={styles.grid}>
        <TelemItem label="电池" value={telem ? telem.battery_pct + '%' : '--'} />
        <TelemItem label="WiFi" value={telem ? telem.wifi_rssi + ' dBm' : '--'} />
        <TelemItem label="左电机" value={telem ? String(telem.motor_l_pwm) : '--'} />
        <TelemItem label="右电机" value={telem ? String(telem.motor_r_pwm) : '--'} />
        <TelemItem label="左TOF" value={telem?.tof_dist_l !== undefined ? telem.tof_dist_l + 'mm' : '--'} />
        <TelemItem label="右TOF" value={telem?.tof_dist_r !== undefined ? telem.tof_dist_r + 'mm' : '--'} />
        <TelemItem label="充电状态" value={dockStateStr(telem?.dock_state)} />
        <TelemItem label="堆内存" value={telem ? (telem.free_heap / 1024).toFixed(0) + ' kB' : '--'} />
      </View>

      {/* Edge warning */}
      {(telem?.tof_edge_state ?? 0) > 0 && (
        <View style={styles.edgeWarn}>
          <Text style={styles.edgeWarnText}>⚠ 桌面边缘!</Text>
        </View>
      )}

      {/* Quick expressions */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>快捷表情</Text>
        <View style={styles.exprRow}>
          {Object.entries(EXPR_EMOJI).map(([name, emoji]) => (
            <TouchableOpacity
              key={name}
              style={styles.exprBtn}
              onPress={() => sendExpr(name)}
            >
              <Text style={styles.exprEmoji}>{emoji}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      {/* Quick actions */}
      <View style={styles.actionRow}>
        <TouchableOpacity
          style={styles.actionBtn}
          onPress={() => bleService.sendCommand({ cmd: 'stop' })}
        >
          <Text style={styles.actionBtnText}>站立</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.actionBtn}
          onPress={() => {
            bleService.sendCommand({ cmd: 'expression', params: { type: 'sleep' } });
            bleService.sendCommand({ cmd: 'animation', params: { name: 'crouch' } });
          }}
        >
          <Text style={styles.actionBtnText}>休息</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.actionBtn}
          onPress={() => bleService.sendCommand({ cmd: 'dock_go' })}
        >
          <Text style={styles.actionBtnText}>回充</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

function TelemItem({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.telemItem}>
      <Text style={styles.telemLabel}>{label}</Text>
      <Text style={styles.telemValue}>{value}</Text>
    </View>
  );
}

function dockStateStr(s?: number): string {
  const states = ['待机', '搜索坞', '接近中', '对接中', '充电中', '已充满', '错误', '已取消'];
  return s !== undefined ? states[s] ?? '未知' : '--';
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0d1117' },
  content: { padding: 16, gap: 12 },
  badge: { alignSelf: 'center', paddingHorizontal: 16, paddingVertical: 6, borderRadius: 12 },
  badgeOn: { backgroundColor: '#1a3a2a' },
  badgeOff: { backgroundColor: '#3a1a1a' },
  badgeText: { color: '#c9d1d9', fontSize: 13 },
  card: { backgroundColor: '#161b22', borderRadius: 12, padding: 16, borderWidth: 1, borderColor: '#30363d' },
  cardTitle: { color: '#58a6ff', fontSize: 14, fontWeight: '600', marginBottom: 8 },
  bigValue: { color: '#f0f6fc', fontSize: 36, fontWeight: '300', textAlign: 'center' },
  subValue: { color: '#8b949e', fontSize: 13, textAlign: 'center', marginTop: 4 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  telemItem: {
    width: '47%', backgroundColor: '#161b22', borderRadius: 8,
    padding: 12, borderWidth: 1, borderColor: '#30363d',
  },
  telemLabel: { color: '#8b949e', fontSize: 12 },
  telemValue: { color: '#f0f6fc', fontSize: 16, fontWeight: '600', marginTop: 2 },
  edgeWarn: {
    backgroundColor: '#3a1a1a', borderRadius: 8,
    padding: 12, borderWidth: 1, borderColor: '#da3633', alignItems: 'center',
  },
  edgeWarnText: { color: '#f85149', fontWeight: '700', fontSize: 16 },
  exprRow: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-around' },
  exprBtn: { padding: 6 },
  exprEmoji: { fontSize: 28 },
  actionRow: { flexDirection: 'row', gap: 10 },
  actionBtn: {
    flex: 1, backgroundColor: '#1f6feb', borderRadius: 10,
    paddingVertical: 14, alignItems: 'center',
  },
  actionBtnText: { color: '#fff', fontWeight: '700', fontSize: 15 },
});
