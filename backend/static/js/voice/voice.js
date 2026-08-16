/**
 * Voice controller — brauzerning ichki Web Speech API dan foydalanadi:
 *  - SpeechRecognition -> Speech-to-Text (mikrofon)
 *  - speechSynthesis   -> Text-to-Speech (ayol ovoz, imkon qadar o'zbek/rus tiliga yaqin)
 *
 * Bu tashqi STT/TTS provider va API key talab qilmaydi, lekin qurilma/brauzerga
 * bog'liq (Android Chrome/Telegram ichida odatda ishlaydi; ba'zi brauzerlarda
 * cheklangan bo'lishi mumkin). Agar kelajakda maxsus ayol ovoz kerak bo'lsa,
 * bu joyga tashqi TTS provayder (masalan ElevenLabs/Google Cloud TTS) ulanadi.
 */
const Voice = (() => {
  let recognition = null;
  let listening = false;
  let onResultCallback = null;
  let onAmplitudeCallback = null;
  let ttsSettings = { speed: 1.0, enabled: true };

  function init({ onResult, onAmplitude }) {
    onResultCallback = onResult;
    onAmplitudeCallback = onAmplitude;

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      recognition = new SpeechRecognition();
      recognition.lang = 'uz-UZ';
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;

      recognition.onresult = (event) => {
        const text = event.results[0][0].transcript;
        if (onResultCallback) onResultCallback(text);
      };
      recognition.onend = () => {
        listening = false;
        document.getElementById('mic-btn')?.classList.remove('recording');
      };
      recognition.onerror = () => {
        listening = false;
        document.getElementById('mic-btn')?.classList.remove('recording');
      };
    }
  }

  function isSupported() {
    return !!recognition;
  }

  function toggleListening() {
    if (!recognition) {
      alert("Bu brauzerda ovozli kiritish (Speech Recognition) qo'llab-quvvatlanmaydi.");
      return;
    }
    if (listening) {
      recognition.stop();
      listening = false;
    } else {
      recognition.start();
      listening = true;
      document.getElementById('mic-btn')?.classList.add('recording');
    }
  }

  function speak(text) {
    if (!ttsSettings.enabled) return;
    if (!('speechSynthesis' in window)) return;

    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'uz-UZ';
    utter.rate = ttsSettings.speed || 1.0;
    utter.pitch = 1.15; // ayol ovoz effektiga yaqinlashtirish

    const voices = window.speechSynthesis.getVoices();
    const femaleVoice = voices.find(v =>
      /uz|ru/i.test(v.lang) && /female|ayol|жен/i.test(v.name)
    ) || voices.find(v => /uz/i.test(v.lang)) || voices.find(v => /ru/i.test(v.lang));
    if (femaleVoice) utter.voice = femaleVoice;

    let elapsed = 0;
    const duration = Math.max(text.length * 60, 800);
    const interval = setInterval(() => {
      elapsed += 100;
      const level = 0.4 + 0.6 * Math.abs(Math.sin(elapsed / 120));
      if (onAmplitudeCallback) onAmplitudeCallback(level);
      if (elapsed >= duration) clearInterval(interval);
    }, 100);

    utter.onend = () => {
      clearInterval(interval);
      if (onAmplitudeCallback) onAmplitudeCallback(0);
    };

    window.speechSynthesis.speak(utter);
  }

  function setSettings(newSettings) {
    ttsSettings = { ...ttsSettings, ...newSettings };
  }

  return { init, isSupported, toggleListening, speak, setSettings };
})();
