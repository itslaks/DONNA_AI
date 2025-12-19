export function initWebSocketClient(callbacks) {
  if (!window.io) {
    console.error("Socket.IO not available");
    return null;
  }

  const socket = io({
    transports: ['websocket', 'polling'],
    reconnection: true,
    reconnectionDelay: 1000,
    reconnectionAttempts: 5
  });

  socket.on('connect', () => {
    console.log('✅ Socket.IO connected');
    callbacks.onConnect?.();
  });

  socket.on('disconnect', () => {
    console.log('⚠️ Socket.IO disconnected');
    callbacks.onDisconnect?.();
  });

  socket.on('connect_error', (error) => {
    console.error('❌ Socket.IO connection error:', error);
    callbacks.onError?.(error);
  });

  socket.on('search_progress', (data) => {
    console.log('📊 Search progress:', data);
    callbacks.onProgress?.(data);
  });

  return {
    socket,
    joinSearchRoom(searchId) {
      socket.emit('join_search_room', { search_id: searchId });
    },
    leaveSearchRoom(searchId) {
      socket.emit('leave_search_room', { search_id: searchId });
    }
  };
}