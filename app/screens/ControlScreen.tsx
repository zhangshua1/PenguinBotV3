// PenguinBot V3 — Control Screen (Joystick + Actions)
import React, { useState, useCallback } from 'react';
import {
  View, Text, StyleSheet, TouchableOpacity, ScrollView,
} from 'react-native';
import { bleService } from '../services/bleService';

const PRESETS = [
  { label: '挥手', anim: 'wave' },
  { label: '跳舞', anim: 'dance' },
  { label: '蹲下', anim: 'crouch' },
  { label: '伸展', anim: 'stretch' },
  { label: '张望', anim: 'look' },
  { label: '待机', anim: 'idle' },
];

export default function ControlScreen() {
  const [speed, setSpeed] = useState(100);
  const [activeDir, setActiveDir] = useState<string | null>(null);

  const move = useCallback((dir: string) => {
    if (dir === 'stop') {
      bleService.sendCommand({ cmd: 'stop' });
      setActiveDir(null);
      return;
    }
    const turn = dir === 'left' ? -80 : dir === 'right' ? 80 : 0;
    const fwd = dir === 'backward' ? -speed : dir === 'forward' ? speed : 0;
    bleService.sendCommand({
      cmd: 'move',
      params: { direction: dir, speed: fwd || turn, turn, duration_ms: 2000 },
    });
    setActiveDir(dir);
  }, [speed]);

  const stop = () => { bleService.sendCommand({ cmd: 'stop' }); setActiveDir(null); };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Speed slider (not native RN but a simple row of buttons) */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>速度: {speed}</Text>
        <View style={styles.speedRow}>
          {[30, 60, 100, 150, 200, 255].map((v) => (
            <TouchableOpacity
              key={v}
              style={[styles.speedChip, speed === v && styles.speedChipActive]}
              onPress={() => setSpeed(v)}
            >
              <Text style={[styles.speedChipText, speed === v && styles.speedChipTextActive]}>
                {v}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      {/* D-Pad */}
      <View style={styles.dpadContainer}>
        <View style={styles.dpadRow}>
          <View style={styles.dpadEmpty} />
          <TouchableOpacity
            style={[styles.dpadBtn, activeDir === 'forward' && styles.dpadActive]}
            onPressIn={() => move('forward')}
            onPressOut={stop}
          >
            <Text style={styles.dpadText}>▲</Text>
          </TouchableOpacity>
          <View style={styles.dpadEmpty} />
        </View>
        <View style={styles.dpadRow}>
          <TouchableOpacity
            style={[styles.dpadBtn, activeDir === 'left' && styles.dpadActive]}
            onPressIn={() => move('left')}
            onPressOut={stop}
          >
            <Text style={styles.dpadText}>◀</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.dpadStop} onPress={stop}>
            <Text style={styles.dpadStopText}>■</Text>
          </TouchableOpacity>
          <TouchableOpacity
            style={[styles.dpadBtn, activeDir === 'right' && styles.dpadActive]}
            onPressIn={() => move('right')}
            onPressOut={stop}
          >
            <Text style={styles.dpadText}>▶</Text>
          </TouchableOpacity>
        </View>
        <View style={styles.dpadRow}>
          <View style={styles.dpadEmpty} />
          <TouchableOpacity
            style={[styles.dpadBtn, activeDir === 'backward' && styles.dpadActive]}
            onPressIn={() => move('backward')}
            onPressOut={stop}
          >
            <Text style={styles.dpadText}>▼</Text>
          </TouchableOpacity>
          <View style={styles.dpadEmpty} />
        </View>
      </View>

      {/* Preset animations */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>动作预设</Text>
        <View style={styles.presetRow}>
          {PRESETS.map((p) => (
            <TouchableOpacity
              key={p.anim}
              style={styles.presetBtn}
              onPress={() => bleService.sendCommand({ cmd: 'animation', params: { name: p.anim } })}
            >
              <Text style={styles.presetText}>{p.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>

      {/* Servo sliders placeholder */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>舵机控制</Text>
        <Text style={styles.hint}>WebUI 端提供完整舵机滑块控制</Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0d1117' },
  content: { padding: 16, gap: 16 },
  card: {
    backgroundColor: '#161b22', borderRadius: 12, padding: 16,
    borderWidth: 1, borderColor: '#30363d',
  },
  cardTitle: { color: '#58a6ff', fontSize: 14, fontWeight: '600', marginBottom: 10 },
  speedRow: { flexDirection: 'row', gap: 6, flexWrap: 'wrap' },
  speedChip: {
    paddingHorizontal: 14, paddingVertical: 8, borderRadius: 8,
    backgroundColor: '#21262d', borderWidth: 1, borderColor: '#30363d',
  },
  speedChipActive: { backgroundColor: '#1f6feb', borderColor: '#58a6ff' },
  speedChipText: { color: '#8b949e', fontSize: 13 },
  speedChipTextActive: { color: '#fff', fontWeight: '600' },
  dpadContainer: { alignItems: 'center', gap: 8 },
  dpadRow: { flexDirection: 'row', gap: 8 },
  dpadBtn: {
    width: 64, height: 64, borderRadius: 14, borderWidth: 2,
    borderColor: '#58a6ff', alignItems: 'center', justifyContent: 'center',
    backgroundColor: 'transparent',
  },
  dpadActive: { backgroundColor: '#1f6feb33' },
  dpadText: { color: '#58a6ff', fontSize: 24 },
  dpadStop: {
    width: 64, height: 64, borderRadius: 14, borderWidth: 2,
    borderColor: '#f85149', alignItems: 'center', justifyContent: 'center',
    backgroundColor: '#f8514920',
  },
  dpadStopText: { color: '#f85149', fontSize: 20, fontWeight: '700' },
  dpadEmpty: { width: 64, height: 64 },
  presetRow: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  presetBtn: {
    paddingHorizontal: 16, paddingVertical: 10, borderRadius: 8,
    borderWidth: 1, borderColor: '#58a6ff',
  },
  presetText: { color: '#58a6ff', fontSize: 13 },
  hint: { color: '#8b949e', fontSize: 13, fontStyle: 'italic' },
});
