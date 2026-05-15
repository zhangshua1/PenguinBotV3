// PenguinBot V3 — AI Chat Screen
import React, { useState, useRef, useEffect } from 'react';
import {
  View, Text, TextInput, TouchableOpacity,
  StyleSheet, ScrollView, KeyboardAvoidingView, Platform,
} from 'react-native';
import { useBotStore } from '../store';
import { bleService } from '../services/bleService';

export default function ChatScreen() {
  const messages = useBotStore((s) => s.chatMessages);
  const addMsg = useBotStore((s) => s.addChatMessage);
  const clearChat = useBotStore((s) => s.clearChat);
  const telem = useBotStore((s) => s.telemetry);

  const [input, setInput] = useState('');
  const scrollRef = useRef<ScrollView>(null);

  useEffect(() => {
    // Monitor for assistant replies via telemetry
    if (telem?.last_reply && telem.last_reply.length > 0 && telem.conv_state === 5) {
      // handled once via telemetry update in dashboard, but also handle here
    }
  }, [telem]);

  // Listen for telemetry replies
  useEffect(() => {
    let lastText = '';
    bleService.onTelemetry((t) => {
      if (t.last_reply && t.last_reply !== lastText && t.conv_state === 5) {
        lastText = t.last_reply;
        addMsg('assistant', t.last_reply);
      }
    });
  }, [addMsg]);

  const send = () => {
    const text = input.trim();
    if (!text) return;
    addMsg('user', text);
    setInput('');
    bleService.sendCommand({ cmd: 'chat', params: { text } });
  };

  const convStateStr = (s?: number): string => {
    const states = ['待机', '聆听中', 'ASR中', '思考中', '说话中', '显示回复', '出错'];
    return s !== undefined ? states[s] ?? '未知' : '待机';
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      keyboardVerticalOffset={88}
    >
      {/* Status */}
      <View style={styles.statusBar}>
        <Text style={styles.statusText}>
          {convStateStr(useBotStore.getState().telemetry?.conv_state)}
        </Text>
      </View>

      {/* Messages */}
      <ScrollView
        ref={scrollRef}
        style={styles.msgList}
        contentContainerStyle={styles.msgContent}
        onContentSizeChange={() => scrollRef.current?.scrollToEnd()}
      >
        {messages.map((m, i) => (
          <View
            key={i}
            style={[
              styles.msg,
              m.role === 'user' ? styles.msgUser :
              m.role === 'assistant' ? styles.msgAsst :
              styles.msgSys,
            ]}
          >
            <Text style={m.role === 'user' ? styles.textUser : styles.textAsst}>
              {m.text}
            </Text>
          </View>
        ))}
      </ScrollView>

      {/* Input */}
      <View style={styles.inputRow}>
        <TextInput
          style={styles.input}
          value={input}
          onChangeText={setInput}
          placeholder="输入消息..."
          placeholderTextColor="#484f58"
          maxLength={200}
          onSubmitEditing={send}
          returnKeyType="send"
        />
        <TouchableOpacity style={styles.sendBtn} onPress={send}>
          <Text style={styles.sendBtnText}>发送</Text>
        </TouchableOpacity>
      </View>

      {/* Actions */}
      <View style={styles.actions}>
        <TouchableOpacity
          style={styles.actionChip}
          onPress={() => {
            bleService.sendCommand({ cmd: 'stop' });
            addMsg('system', '正在聆听...');
          }}
        >
          <Text style={styles.actionChipText}>🎙️ 语音触发</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.actionChipDanger} onPress={clearChat}>
          <Text style={styles.actionChipTextDanger}>新对话</Text>
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0d1117' },
  statusBar: {
    alignItems: 'center', paddingVertical: 8,
    borderBottomWidth: 1, borderColor: '#21262d',
  },
  statusText: { color: '#d2991d', fontSize: 13 },
  msgList: { flex: 1 },
  msgContent: { padding: 12, gap: 8 },
  msg: {
    maxWidth: '80%', paddingHorizontal: 14, paddingVertical: 10,
    borderRadius: 14,
  },
  msgUser: { alignSelf: 'flex-end', backgroundColor: '#1f6feb' },
  msgAsst: { alignSelf: 'flex-start', backgroundColor: '#161b22', borderWidth: 1, borderColor: '#58a6ff' },
  msgSys: { alignSelf: 'center', backgroundColor: '#21262d' },
  textUser: { color: '#fff', fontSize: 15, lineHeight: 20 },
  textAsst: { color: '#c9d1d9', fontSize: 15, lineHeight: 20 },
  inputRow: { flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderColor: '#21262d' },
  input: {
    flex: 1, backgroundColor: '#161b22', borderRadius: 10,
    paddingHorizontal: 14, paddingVertical: 10, color: '#c9d1d9',
    fontSize: 15, borderWidth: 1, borderColor: '#30363d',
  },
  sendBtn: {
    backgroundColor: '#1f6feb', borderRadius: 10,
    paddingHorizontal: 18, justifyContent: 'center',
  },
  sendBtnText: { color: '#fff', fontWeight: '600', fontSize: 15 },
  actions: { flexDirection: 'row', padding: 10, gap: 8 },
  actionChip: {
    paddingHorizontal: 14, paddingVertical: 8, borderRadius: 8,
    borderWidth: 1, borderColor: '#58a6ff',
  },
  actionChipText: { color: '#58a6ff', fontSize: 13 },
  actionChipDanger: {
    paddingHorizontal: 14, paddingVertical: 8, borderRadius: 8,
    borderWidth: 1, borderColor: '#f85149',
  },
  actionChipTextDanger: { color: '#f85149', fontSize: 13 },
});
