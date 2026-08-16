/**
 * Avatar controller — endi HAQIQIY GLB modelni (anime_girl_casual_outfit)
 * yuklaydi.
 *
 * ESLATMA: bu model rigsiz (skeleton yo'q, animatsiya yo'q, blendshape
 * yo'q) — Sketchfab'dan statik "pose" sifatida yuklab olingan. Shuning
 * uchun HAQIQIY qo'l/oyoq harakati yoki yuz ifodalari (jilmayish/yig'lash)
 * hozircha mumkin emas — bu suyak (bone) harakatini talab qiladi, uni
 * faqat modelni rigging qilingandan keyin (masalan Mixamo orqali) olish
 * mumkin.
 *
 * Hozircha "jonlantirish" butun figura (root group)ni procedural
 * transform qilish orqali amalga oshiriladi — breathing/bob, sway,
 * tilt, va emotionga qarab turlicha "tana tili" (body language):
 * happy -> tez va yengil sakrash, sad -> sekin va past egilish,
 * surprised -> keskin sakrash, va h.k. Bu ko'z va og'iz emas, balki
 * butun figura harakati orqali hissiyot tuyg'usini beradi.
 *
 * KEYINGI QADAM: model Mixamo orqali rigging qilinsa (skeleton + walk/
 * idle/wave/talk animatsiyalari bilan qayta eksport qilinsa), shu fayl
 * `mixer`/`AnimationMixer` orqali haqiqiy skeletal animatsiyalarni
 * ishlatadigan qilib yangilanadi — pastdagi `mixer` o'zgaruvchisi va
 * `loadModel()` ichidagi animatsiya-yuklash bloki aynan shu kun uchun
 * tayyorlab qo'yilgan.
 */
const Avatar = (() => {
  let scene, camera, renderer, clock;
  let root;               // butun modelning tashqi group'i (procedural harakat shu yerga qo'llanadi)
  let modelGroup = null;   // GLB'dan yuklangan asl model
  let mixer = null;        // kelajakda skeletal animatsiyalar uchun (hozircha bo'sh)
  let rimLights = [];

  let currentEmotion = 'neutral';
  let currentAnimation = 'idle';
  let talkLevel = 0;
  let settings = { animationEnabled: true, lipSyncEnabled: true };

  // Har bir emotion uchun "tana tili" parametrlari:
  // bobSpeed/bobAmp - yuqori-past tebranish, swaySpeed/swayAmp - chapga-o'ngga,
  // tiltX - tana oldinga-orqaga moyilligi, color - atrof yorug'lik rangi
  const EMOTION_PROFILES = {
    neutral:   { bobSpeed: 1.2, bobAmp: 0.012, swaySpeed: 0.4, swayAmp: 0.02, tiltX: 0,     color: 0xffffff },
    happy:     { bobSpeed: 2.4, bobAmp: 0.022, swaySpeed: 0.9, swayAmp: 0.03, tiltX: 0.02,  color: 0xffd166 },
    excited:   { bobSpeed: 3.2, bobAmp: 0.03,  swaySpeed: 1.3, swayAmp: 0.04, tiltX: 0.03,  color: 0xff6b6b },
    sad:       { bobSpeed: 0.7, bobAmp: 0.008, swaySpeed: 0.25,swayAmp: 0.015,tiltX: -0.08, color: 0x8ecae6 },
    worried:   { bobSpeed: 2.6, bobAmp: 0.006, swaySpeed: 1.6, swayAmp: 0.01, tiltX: -0.03, color: 0xcdb4db },
    thinking:  { bobSpeed: 1.0, bobAmp: 0.01,  swaySpeed: 0.5, swayAmp: 0.03, tiltX: 0.01,  color: 0xa0c4ff },
    surprised: { bobSpeed: 1.2, bobAmp: 0.012, swaySpeed: 0.4, swayAmp: 0.02, tiltX: 0.05,  color: 0xffadad },
    confused:  { bobSpeed: 1.4, bobAmp: 0.01,  swaySpeed: 1.1, swayAmp: 0.05, tiltX: 0,     color: 0xbdb2ff },
    angry:     { bobSpeed: 3.0, bobAmp: 0.006, swaySpeed: 2.2, swayAmp: 0.015,tiltX: 0.02,  color: 0xef476f },
  };

  function init(containerId) {
    const container = document.getElementById(containerId);
    const width = container.clientWidth;
    const height = container.clientHeight;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(32, width / height, 0.1, 100);
    camera.position.set(0, 1.35, 3.4);
    camera.lookAt(0, 1.1, 0);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    if ('outputColorSpace' in renderer) renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.appendChild(renderer.domElement);

    const key = new THREE.DirectionalLight(0xffffff, 1.4);
    key.position.set(2, 4, 3);
    scene.add(key);
    scene.add(new THREE.AmbientLight(0xffffff, 0.9));

    const rim1 = new THREE.PointLight(0xff6ec7, 0.8, 10);
    rim1.position.set(-2, 1.4, -1.5);
    scene.add(rim1);
    const rim2 = new THREE.PointLight(0x6c4bd6, 0.5, 10);
    rim2.position.set(2, 0.5, -1.5);
    scene.add(rim2);
    rimLights = [rim1, rim2];

    root = new THREE.Group();
    scene.add(root);

    loadModel();

    clock = new THREE.Clock();
    animate();

    window.addEventListener('resize', () => {
      const w = container.clientWidth, h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    });
  }

  function loadModel() {
    const loader = new THREE.GLTFLoader();
    Chat?.setStatus?.('Model yuklanmoqda...');
    loader.load(
      '/static/models/avatar.glb',
      (gltf) => {
        modelGroup = gltf.scene;

        // Modelni markazlashtirish va bo'yini kameraga moslashtirish uchun
        // avtomatik masshtablash (model qanday o'lchamda eksport qilingan
        // bo'lishidan qat'i nazar to'g'ri ko'rinishi uchun).
        const box = new THREE.Box3().setFromObject(modelGroup);
        const size = new THREE.Vector3();
        box.getSize(size);

        const targetHeight = 1.75;
        const scale = size.y > 0 ? targetHeight / size.y : 1;
        modelGroup.scale.setScalar(scale);

        // Qayta hisoblash (scale qo'llangandan keyin)
        const box2 = new THREE.Box3().setFromObject(modelGroup);
        const center2 = new THREE.Vector3();
        box2.getCenter(center2);
        const min2 = box2.min;

        modelGroup.position.x -= center2.x;
        modelGroup.position.z -= center2.z;
        modelGroup.position.y -= min2.y; // oyoq yerga tegib turishi uchun

        root.add(modelGroup);

        // Agar modelda animatsiya klip bo'lsa (hozir yo'q, lekin kelajakda
        // rigging qilingan versiya yuklansa avtomatik ishlaydi):
        if (gltf.animations && gltf.animations.length > 0) {
          mixer = new THREE.AnimationMixer(modelGroup);
          const idleClip = gltf.animations.find(c => /idle/i.test(c.name)) || gltf.animations[0];
          mixer.clipAction(idleClip).play();
        }

        Chat?.setStatus?.('Tayyor');
      },
      undefined,
      (error) => {
        console.error('GLB modelni yuklashda xatolik:', error);
        Chat?.setStatus?.('Model yuklanmadi');
      }
    );
  }

  function setSettings(newSettings) {
    settings = { ...settings, ...newSettings };
  }

  let reactionJump = 0;
  let reactionJumpTime = -10;

  function setEmotion(emotion) {
    currentEmotion = EMOTION_PROFILES[emotion] ? emotion : 'neutral';
    const profile = EMOTION_PROFILES[currentEmotion];
    rimLights.forEach((light) => {
      light.color.setHex(profile.color);
    });
    triggerReaction(currentEmotion);
  }

  function triggerReaction(emotion) {
    // Bir martalik "reaksiya" harakati — emotion o'zgarganda darhol seziladi
    if (!root || !settings.animationEnabled || !clock) return;
    const jumpByEmotion = {
      surprised: 0.09,
      excited: 0.07,
      happy: 0.05,
      angry: 0.03,
    };
    const jump = jumpByEmotion[emotion];
    if (jump) {
      reactionJump = jump;
      reactionJumpTime = clock.elapsedTime;
    }
  }

  function setAnimation(animationName) {
    currentAnimation = animationName;
  }

  function setTalkLevel(level) {
    talkLevel = level;
  }

  function animate() {
    requestAnimationFrame(animate);
    const dt = clock.getDelta();
    const t = clock.elapsedTime;

    if (mixer) mixer.update(dt);

    if (root && settings.animationEnabled) {
      const profile = EMOTION_PROFILES[currentEmotion];

      // Breathing / idle bob
      let bob = Math.sin(t * profile.bobSpeed) * profile.bobAmp;

      // Gapirayotganda (talking) qo'shimcha "energiya" bounce
      if (currentAnimation === 'talking') {
        bob += Math.abs(Math.sin(t * 10)) * 0.02 * Math.max(talkLevel, 0.3);
      }

      // Bir martalik reaksiya sakrashi (exponensial pasayadi)
      const sinceReaction = t - reactionJumpTime;
      let reactionOffset = 0;
      if (sinceReaction >= 0 && sinceReaction < 0.6) {
        reactionOffset = reactionJump * Math.sin(sinceReaction * Math.PI / 0.6) * Math.exp(-sinceReaction * 2);
      }

      root.position.y = bob + reactionOffset;

      // Chapga-o'ngga tebranish (sway)
      root.rotation.y = Math.sin(t * profile.swaySpeed) * profile.swayAmp;

      // Oldinga-orqaga moyillik (tiltX) + thinking holatida boshni egish effekti
      let tiltX = profile.tiltX;
      if (currentAnimation === 'thinking') {
        tiltX += Math.sin(t * 0.8) * 0.03 - 0.02;
      }
      root.rotation.x += (tiltX - root.rotation.x) * Math.min(dt * 3, 1);
    } else if (root) {
      root.position.y = 0;
      root.rotation.set(0, 0, 0);
    }

    renderer.render(scene, camera);
  }

  return { init, setEmotion, setAnimation, setTalkLevel, setSettings };
})();
