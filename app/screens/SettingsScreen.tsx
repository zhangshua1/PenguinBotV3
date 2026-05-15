// PenguinBot V3 — Settings Screen
import React, { useState } from 'react';
import {
  View, Text, TextInput, TouchableOpacity,
  StyleSheet, ScrollView, Alert,
} from 'react-native';
import { bleService } from '../services/bleService';
import { useBotStore } from '../store';

export default function SettingsScreen() {
  const telem = useBotStore((s) => s.telemetry);
  const [llmKey, setLlmKey] = useState('');
  const [wakEn, setWakEn] = useState(true);
  const [wakThr, setWakThr] = useState('0.65');

  const send = (cmd: string, params?: Record<string, unknown>) => {
    bleService.sendCommand({ cmd, params });
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* PID */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>PID 参数</Text>
        <Text style={styles.subTitle}>角度环 (外环)</Text>
        <PidRow
          label="Kp" value={telem?.pid_angle?.kp ?? 45.0}
          onChange={(v) => send('pid_set', { loop: 'angle', kp: v, ki: telem?.pid_angle?.ki ?? 4.0, kd: telem?.pid_angle?.kd ?? 0.4 })}
        />
        <PidRow
          label="Ki" value={telem?.pid_angle?.ki ?? 4.0}
          onChange={(v) => send('pid_set', { loop: 'angle', kp: telem?.pid_angle?.kp ?? 45.0, ki: v, kd: telem?.pid_angle?.kd ?? 0.4 })}
        />
        <PidRow
          label="Kd" value={telem?.pid_angle?.kd ?? 0.4}
          onChange={(v) => send('pid_set', { loop: 'angle', kp: telem?.pid_angle?.kp ?? 45.0, ki: telem?.pid_angle?.ki ?? 4.0, kd: v })}
        />
        <Text style={[styles.subTitle, { marginTop: 12 }]}>角速度环 (内环)</Text>
        <PidRow
          label="Kp" value={telem?.pid_rate?.kp ?? 1.0}
          onChange={(v) => send('pid_set', { loop: 'rate', kp: v, ki: telem?.pid_rate?.ki ?? 0.15, kd: telem?.pid_rate?.kd ?? 0.01 })}
        />
        <PidRow
          label="Ki" value={telem?.pid_rate?.ki ?? 0.15}
          onChange={(v) => send('pid_set', { loop: 'rate', kp: telem?.pid_rate?.kp ?? 1.0, ki: v, kd: telem?.pid_rate?.kd ?? 0.01 })}
        />
        <PidRow
          label="Kd" value={telem?.pid_rate?.kd ?? 0.01}
          onChange={(v) => send('pid_set', { loop: 'rate', kp: telem?.pid_rate?.kp ?? 1.0, ki: telem?.pid_rate?.ki ?? 0.15, kd: v })}
        />
        <TouchableOpacity
          style={styles.saveBtn}
          onPress={() => { send('pid_save'); Alert.alert('保存', 'PID 参数已保存到 Flash'); }}
        >
          <Text style={styles.saveBtnText}>保存 PID 到 Flash</Text>
        </TouchableOpacity>
      </View>

      {/* Wake word */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>唤醒词设置</Text>
        <View style={styles.switchRow}>
          <Text style={styles.switchLabel}>启用</Text>
          <TouchableOpacity
            style={[styles.switch, wakEn && styles.switchOn]}
            onPress={() => setWakEn(!wakEn)}
          >
            <View style={[styles.switchThumb, wakEn && styles.switchThumbOn]} />
          </TouchableOpacity>
        </View>
        <Text style={styles.switchLabel}>阈值: {wakThr}</Text>
        <TextInput
          style={styles.input}
          value={wakThr}
          onChangeText={setWakThr}
          keyboardType="decimal-pad"
          placeholder="0.65"
          placeholderTextColor="#484f58"
        />
        <TouchableOpacity
          style={styles.saveBtn}
          onPress={() => {
            send('wake_config', { enable: wakEn, threshold: parseFloat(wakThr) });
            Alert.alert('保存', '唤醒词设置已保存');
          }}
        >
          <Text style={styles.saveBtnText}>保存唤醒词设置</Text>
        </TouchableOpacity>
      </View>

      {/* AI Config */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>AI 配置</Text>
        <TextInput
          style={styles.input}
          value={llmKey}
          onChangeText={setLlmKey}
          placeholder="sk-..."
          placeholderTextColor="#484f58"
          secureTextEntry
        />
        <TouchableOpacity
          style={styles.saveBtn}
          onPress={() => {
            if (llmKey.trim()) {
              send('ai_config', { key: 'llm_key', value: llmKey.trim() });
              Alert.alert('保存', 'API Key 已保存');
            }
          }}
        >
          <Text style={styles.saveBtnText}>保存 API Key</Text>
        </TouchableOpacity>
      </View>

      {/* System */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>系统操作</Text>
        <TouchableOpacity
          style={styles.dangerBtn}
          onPress={() => {
            Alert.alert('确认', '确定要重启机器人吗？', [
              { text: '取消', style: 'cancel' },
              { text: '重启', style: 'destructive', onPress: () => send('reboot') },
            ]);
          }}
        >
          <Text style={styles.dangerBtnText}>重启机器人</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

function PidRow({ label, value, onChange }: {
  label: string; value: number; onChange: (v: number) => void;
}) {
  return (
    <View style={styles.pidRow}>
      <Text style={styles.pidLabel}>{label}</Text>
      <Text style={styles.pidValue}>{value.toFixed(3)}</Text>
      <View style={styles.pidBtns}>
        <TouchableOpacity style={styles.pidAdj} onPress={() => onChange(value - (label === 'Kd' ? 0.01 : 0.1))}>
          <Text style={styles.pidAdjText}>−</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.pidAdj} onPress={() => onChange(value + (label === 'Kd' ? 0.01 : 0.1))}>
          <Text style={styles.pidAdjText}>+</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0d1117' },
  content: { padding: 16, gap: 14 },
  card: {
    backgroundColor: '#161b22', borderRadius: 12, padding: 16,
    borderWidth: 1, borderColor: '#30363d',
  },
  cardTitle: { color: '#58a6ff', fontSize: 16, fontWeight: '700', marginBottom: 12 },
  subTitle: { color: '#8b949e', fontSize: 13, marginBottom: 6 },
  pidRow: {
    flexDirection: 'row', alignItems: 'center',
    paddingVertical: 4, gap: 10,
  },
  pidLabel: { color: '#c9d1d9', fontSize: 14, width: 24 },
  pidValue: { color: '#58a6ff', fontSize: 14, width: 60, textAlign: 'right' },
  pidBtns: { flexDirection: 'row', gap: 6 },
  pidAdj: {
    width: 32, height: 32, borderRadius: 8,
    backgroundColor: '#21262d', borderWidth: 1, borderColor: '#30363d',
    alignItems: 'center', justifyContent: 'center',
  },
  pidAdjText: { color: '#58a6ff', fontSize: 18, fontWeight: '600' },
  saveBtn: {
    marginTop: 12, backgroundColor: '#1f6feb', borderRadius: 8,
    paddingVertical: 12, alignItems: 'center',
  },
  saveBtnText: { color: '#fff', fontWeight: '700', fontSize: 14 },
  switchRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 },
  switchLabel: { color: '#c9d1d9', fontSize: 14, marginBottom: 4 },
  switch: {
    width: 48, height: 28, borderRadius: 14,
    backgroundColor: '#21262d', justifyContent: 'center', paddingHorizontal: 2,
  },
  switchOn: { backgroundColor: '#1f6feb' },
  switchThumb: {
    width: 24, height: 24, borderRadius: 12,
    backgroundColor: '#484f58', alignSelf: 'flex-start',
  },
  switchThumbOn: { backgroundColor: '#fff', alignSelf: 'flex-end' },
  input: {
    backgroundColor: '#0d1117', borderWidth: 1, borderColor: '#30363d',
    borderRadius: 8, paddingHorizontal: 12, paddingVertical: 10,
    color: '#c9d1d9', fontSize: 14, marginTop: 4,
  },
  dangerBtn: {
    backgroundColor: '#da363320', borderRadius: 8, paddingVertical: 12,
    alignItems: 'center', borderWidth: 1, borderColor: '#da3633',
  },
  dangerBtnText: { color: '#f85149', fontWeight: '700', fontSize: 14 },
});
