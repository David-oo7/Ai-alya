(async function () {
  const tg = window.Telegram?.WebApp;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  // Telegram tashqarisida (oddiy brauzerda) test qilish uchun fallback ID
  const initData = tg?.initData || '';
  let telegramId = tg?.initDataUnsafe?.user?.id || 111111111;

  // Backendda foydalanuvchini tasdiqlash/yaratish
  try {
    const resp = await fetch('/api/auth/telegram/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ init_data: initData }),
    });
    if (resp.ok) {
      const data = await resp.json();
      telegramId = data.telegram_id || telegramId;
    }
  } catch (e) {
    console.warn('Auth so\'rovi muvaffaqiyatsiz, test rejimida davom etilmoqda.', e);
  }

  Avatar.init('avatar-container');
  Chat.init(telegramId);
  Voice.init({
    onResult: (text) => {
      document.getElementById('chat-input').value = text;
      Chat.sendMessage(text);
    },
    onAmplitude: (level) => {
      Avatar.setAnimation(level > 0 ? 'talking' : 'idle');
      Avatar.setTalkLevel(level);
    },
  });

  // Chat form
  document.getElementById('chat-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const input = document.getElementById('chat-input');
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    Chat.sendMessage(text);
  });

  document.getElementById('mic-btn').addEventListener('click', () => {
    Voice.toggleListening();
  });

  // Settings panel
  const settingsPanel = document.getElementById('settings-panel');
  document.getElementById('settings-btn').addEventListener('click', () => {
    settingsPanel.classList.toggle('hidden');
  });
  document.getElementById('settings-close').addEventListener('click', () => {
    settingsPanel.classList.add('hidden');
  });

  document.getElementById('setting-animation').addEventListener('change', (e) => {
    Avatar.setSettings({ animationEnabled: e.target.checked });
  });
  document.getElementById('setting-lipsync').addEventListener('change', (e) => {
    Avatar.setSettings({ lipSyncEnabled: e.target.checked });
  });
  document.getElementById('setting-tts').addEventListener('change', (e) => {
    Voice.setSettings({ enabled: e.target.checked });
  });
  document.getElementById('setting-speed').addEventListener('input', (e) => {
    Voice.setSettings({ speed: parseFloat(e.target.value) });
  });

  Chat.setStatus('Salom! Sizga qanday yordam bera olaman?');
  Chat.appendMessage('assistant', 'Salom! Men sizning AI yordamchingizman. Nima haqida gaplashamiz?');
})();
