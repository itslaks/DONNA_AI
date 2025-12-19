export function initWebSocketClient(callbacks) {
  if (!window.io) {
    console.error("Socket.IO not available");
    return null;
  }

  const socket = io(window.location.origin, {
    path: '/socket.io/',
    transports: ['polling', 'websocket'],  // Try polling first, then websocket
    reconnection: true,
    reconnectionDelay: 1000,
    reconnectionAttempts: 10,
    reconnectionDelayMax: 5000,
    timeout: 20000,
    autoConnect: true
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
      if (!searchId) {
        console.error('Cannot join search room: search_id is required');
        return;
      }
      socket.emit('join_search_room', { search_id: searchId });
    },
    leaveSearchRoom(searchId) {
      if (!searchId) {
        console.error('Cannot leave search room: search_id is required');
        return;
      }
      socket.emit('leave_search_room', { search_id: searchId });
    }
  };
}