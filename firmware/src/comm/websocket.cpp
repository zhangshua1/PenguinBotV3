#include "websocket.h"

void WebSocketServer::begin() {
    _ws.onEvent([this](AsyncWebSocket* s, AsyncWebSocketClient* c,
                       AwsEventType t, void* arg, uint8_t* d, size_t l) {
        _onWsEvent(s, c, t, arg, d, l);
    });
    _server.addHandler(&_ws);

    _server.on("/api/status", HTTP_GET, [](AsyncWebServerRequest* req) {
        req->send(200, "application/json", "{\"status\":\"ok\",\"version\":\"3.0.0\"}");
    });

    _server.begin();
    log_i("WebSocket server started on port %d", WS_PORT);
}

void WebSocketServer::broadcastTelemetry(const JsonDocument& doc) {
    if (_ws.count() == 0) return;
    String out;
    serializeJson(doc, out);
    _ws.textAll(out);
}

void WebSocketServer::broadcastEvent(const char* event, const JsonDocument& data) {
    JsonDocument evt(256);
    evt["type"] = "event";
    evt["event"] = event;
    evt["data"] = data;
    String out;
    serializeJson(evt, out);
    _ws.textAll(out);
}

void WebSocketServer::broadcastJPEG(const uint8_t* data, size_t len, uint16_t w, uint16_t h) {
    if (_ws.count() == 0 || len == 0) return;

    // Send header as JSON
    JsonDocument header(128);
    header["type"] = "image";
    header["w"] = w;
    header["h"] = h;
    header["size"] = len;
    String header_str;
    serializeJson(header, header_str);
    _ws.textAll(header_str);

    // Send binary chunks (4KB each)
    const size_t CHUNK = 4096;
    for (size_t offset = 0; offset < len; offset += CHUNK) {
        size_t chunk_len = min(CHUNK, len - offset);
        _ws.binaryAll((uint8_t*)(data + offset), chunk_len);
    }

    // Send end marker
    JsonDocument end_doc(64);
    end_doc["type"] = "image_end";
    end_doc["size"] = len;
    String end_str;
    serializeJson(end_doc, end_str);
    _ws.textAll(end_str);
}

bool WebSocketServer::hasClients() const { return _ws.count() > 0; }

void WebSocketServer::_onWsEvent(AsyncWebSocket* server, AsyncWebSocketClient* client,
                                  AwsEventType type, void* arg, uint8_t* data, size_t len) {
    if (type == WS_EVT_CONNECT) {
        log_i("WS client connected (#%u)", client->id());
    } else if (type == WS_EVT_DISCONNECT) {
        log_i("WS client disconnected");
    } else if (type == WS_EVT_DATA) {
        String msg((char*)data, len);
        if (_handler) _handler(msg.c_str());
    }
}
