const Chat = (() => {
  let conversationId = null;
  let telegramId = null;

  function init(tgId) {
    telegramId = tgId;
  }

  function appendMessage(role, text) {
    const messagesEl = document.getElementById('messages');
    const div = document.createElement('div');
    div.className = `msg ${role}`;
    div.textContent = text;
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  async function sendMessage(text) {
    appendMessage('user', text);
    setStatus("O'ylayapti...");
    Avatar.setAnimation('thinking');
    Avatar.setEmotion('thinking');

    try {
      const resp = await fetch('/api/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          telegram_id: telegramId,
          message: text,
          conversation_id: conversationId,
        }),
      });
      const data = await resp.json();

      if (!resp.ok) {
        appendMessage('assistant', data.detail || 'Xatolik yuz berdi.');
        setStatus('Xatolik');
        return;
      }

      conversationId = data.conversation_id;
      appendMessage('assistant', data.text);
      setStatus('Tayyor');

      Avatar.setEmotion(data.emotion);
      Avatar.setAnimation(data.animation);

      if (data.voice) {
        Voice.speak(data.text);
      }

      setTimeout(() => {
        Avatar.setAnimation('idle');
      }, Math.max(data.text.length * 70, 1200));
    } catch (err) {
      appendMessage('assistant', "Serverga ulanishda xatolik yuz berdi.");
      setStatus('Xatolik');
    }
  }

  function setStatus(text) {
    document.getElementById('status-text').textContent = text;
  }

  return { init, sendMessage, appendMessage, setStatus };
})();
