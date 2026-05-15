// PenguinBot V3 — Mobile App Entry
import React, { useEffect, useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import {
  View, Text, TouchableOpacity, StyleSheet,
  FlatList, Alert, ActivityIndicator,
} from 'react-native';
import DashboardScreen from './screens/DashboardScreen';
import ControlScreen from './screens/ControlScreen';
import ChatScreen from './screens/ChatScreen';
import SettingsScreen from './screens/SettingsScreen';
import { bleService } from './services/bleService';
import { useBotStore } from './store';
import type { Device } from 'react-native-ble-plx';

const Tab = createBottomTabNavigator();

function DiscoverScreen() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [scanning, setScanning] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const connected = useBotStore((s) => s.connected);
  const deviceName = useBotStore((s) => s.deviceName);

  const scan = async () => {
    setScanning(true);
    try {
      const found = await bleService.scan(10);
      setDevices(found);
    } catch (e: any) {
      Alert.alert('扫描失败', e.message);
    } finally {
      setScanning(false);
    }
  };

  const connect = async (device: Device) => {
    setConnecting(true);
    try {
      await bleService.connect(device.id);
      useBotStore.getState().setConnected(true, device.name ?? 'PenguinBot');
    } catch (e: any) {
      Alert.alert('连接失败', e.message);
    } finally {
      setConnecting(false);
    }
  };

  const disconnectDevice = () => {
    bleService.disconnect();
    useBotStore.getState().setConnected(false);
  };

  return (
    <View style={styles.discContainer}>
      {/* Status */}
      <View style={[
        styles.discStatus,
        connected ? styles.discStatusOn : styles.discStatusOff,
      ]}>
        <Text style={styles.discStatusText}>
          {connected ? `已连接: ${deviceName}` : '未连接 — 扫描周围 PenguinBot'}
        </Text>
        {connected && (
          <TouchableOpacity onPress={disconnectDevice} style={styles.discDisconnect}>
            <Text style={styles.discDisconnectText}>断开</Text>
          </TouchableOpacity>
        )}
      </View>

      {/* Scan button */}
      <TouchableOpacity
        style={[styles.discScanBtn, scanning && styles.discScanBtnDisabled]}
        onPress={scan}
        disabled={scanning || connecting}
      >
        {scanning ? (
          <ActivityIndicator color="#fff" />
        ) : (
          <Text style={styles.discScanBtnText}>开始扫描</Text>
        )}
      </TouchableOpacity>

      {/* Device list */}
      <FlatList
        data={devices}
        keyExtractor={(d) => d.id}
        renderItem={({ item }) => (
          <TouchableOpacity
            style={styles.discDevice}
            onPress={() => connect(item)}
            disabled={connecting}
          >
            <View>
              <Text style={styles.discDeviceName}>
                {item.name ?? '未知设备'}
              </Text>
              <Text style={styles.discDeviceId}>{item.id}</Text>
            </View>
            <Text style={styles.discDeviceRssi}>
              {item.rssi ?? '--'} dBm
            </Text>
          </TouchableOpacity>
        )}
        ListEmptyComponent={
          <Text style={styles.discEmpty}>
            {scanning ? '扫描中...' : '点击上方按钮开始扫描'}
          </Text>
        }
        contentContainerStyle={styles.discList}
      />
    </View>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <StatusBar style="light" />
      <Tab.Navigator
        screenOptions={{
          headerStyle: { backgroundColor: '#161b22' },
          headerTintColor: '#58a6ff',
          tabBarStyle: {
            backgroundColor: '#161b22',
            borderTopColor: '#21262d',
            borderTopWidth: 1,
          },
          tabBarActiveTintColor: '#58a6ff',
          tabBarInactiveTintColor: '#484f58',
        }}
      >
        <Tab.Screen
          name="Discover"
          component={DiscoverScreen}
          options={{ title: '发现', tabBarLabel: '发现' }}
        />
        <Tab.Screen
          name="Dashboard"
          component={DashboardScreen}
          options={{ title: '仪表盘', tabBarLabel: '仪表盘' }}
        />
        <Tab.Screen
          name="Control"
          component={ControlScreen}
          options={{ title: '控制', tabBarLabel: '控制' }}
        />
        <Tab.Screen
          name="Chat"
          component={ChatScreen}
          options={{ title: 'AI 对话', tabBarLabel: '对话' }}
        />
        <Tab.Screen
          name="Settings"
          component={SettingsScreen}
          options={{ title: '设置', tabBarLabel: '设置' }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
}

const styles = StyleSheet.create({
  discContainer: { flex: 1, backgroundColor: '#0d1117' },
  discStatus: {
    flexDirection: 'row', alignItems: 'center',
    padding: 14, margin: 12, borderRadius: 10,
  },
  discStatusOn: { backgroundColor: '#1a3a2a' },
  discStatusOff: { backgroundColor: '#161b22', borderWidth: 1, borderColor: '#30363d' },
  discStatusText: { color: '#c9d1d9', flex: 1, fontSize: 14 },
  discDisconnect: {
    paddingHorizontal: 14, paddingVertical: 6, borderRadius: 6,
    backgroundColor: '#da363340',
  },
  discDisconnectText: { color: '#f85149', fontSize: 13, fontWeight: '600' },
  discScanBtn: {
    marginHorizontal: 12, marginBottom: 10, backgroundColor: '#1f6feb',
    borderRadius: 10, paddingVertical: 14, alignItems: 'center',
  },
  discScanBtnDisabled: { opacity: 0.5 },
  discScanBtnText: { color: '#fff', fontWeight: '700', fontSize: 16 },
  discList: { paddingHorizontal: 12 },
  discDevice: {
    flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center',
    backgroundColor: '#161b22', borderRadius: 8, padding: 14,
    marginBottom: 8, borderWidth: 1, borderColor: '#30363d',
  },
  discDeviceName: { color: '#f0f6fc', fontSize: 15, fontWeight: '600' },
  discDeviceId: { color: '#8b949e', fontSize: 11, marginTop: 2 },
  discDeviceRssi: { color: '#58a6ff', fontSize: 13 },
  discEmpty: { color: '#484f58', textAlign: 'center', marginTop: 40, fontSize: 14 },
});
