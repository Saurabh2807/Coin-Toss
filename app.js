/* Coin Toss PWA - Core Logic */

// Premium Coin Graphics Specifications
const COIN_CONFIGS = {
  '1': {
    colorClass: 'silver',
    headsImg: 'coin_1_heads.png',
    tailsImg: 'coin_1_tails.png'
  },
  '2': {
    colorClass: 'silver',
    headsImg: 'coin_2_heads.png',
    tailsImg: 'coin_2_tails.png'
  },
  '5': {
    colorClass: 'gold',
    headsImg: 'coin_5_heads.png',
    tailsImg: 'coin_5_tails.png'
  },
  '10': {
    colorClass: 'bimetallic',
    headsImg: 'coin_10_heads.png',
    tailsImg: 'coin_10_tails.png'
  },
  '20': {
    colorClass: 'bimetallic-12',
    headsImg: 'coin_20_heads.png',
    tailsImg: 'coin_20_tails.png'
  }
};

// Web Audio API Synthesizer Class
class SoundGenerator {
  constructor() {
    this.ctx = null;
    this.enabled = true;
    this.spinNodes = null;
  }

  init() {
    if (!this.ctx) {
      this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  playSpin(duration) {
    if (!this.enabled) return;
    this.init();
    this.stopSpin();

    const ctx = this.ctx;
    const now = ctx.currentTime;

    // Resonant oscillator mimicking spinning metal
    const osc = ctx.createOscillator();
    const filter = ctx.createBiquadFilter();
    const gainNode = ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(420, now);

    // FM LFO (frequency modulation for rotation wobble ring)
    const fmLfo = ctx.createOscillator();
    const fmLfoGain = ctx.createGain();
    fmLfo.frequency.value = 14; // 14 Hz rotation speed hum
    fmLfoGain.gain.value = 50;  // depth of pitch sweep

    fmLfo.connect(fmLfoGain);
    fmLfoGain.connect(osc.frequency);

    // Bandpass filter to make it sound hollow/metallic
    filter.type = 'bandpass';
    filter.frequency.value = 900;
    filter.Q.value = 4;

    // Modulate bandpass frequency to create whoosh sweep
    const filterLfo = ctx.createOscillator();
    const filterLfoGain = ctx.createGain();
    filterLfo.frequency.value = 7;
    filterLfoGain.gain.value = 400;
    filterLfo.connect(filterLfoGain);
    filterLfoGain.connect(filter.frequency);

    // Volume envelope
    gainNode.gain.setValueAtTime(0, now);
    gainNode.gain.linearRampToValueAtTime(0.06, now + 0.08);
    // Smooth release
    gainNode.gain.setValueAtTime(0.06, now + duration - 0.25);
    gainNode.gain.linearRampToValueAtTime(0, now + duration);

    osc.connect(filter);
    filter.connect(gainNode);
    gainNode.connect(ctx.destination);

    osc.start(now);
    fmLfo.start(now);
    filterLfo.start(now);

    osc.stop(now + duration);
    fmLfo.stop(now + duration);
    filterLfo.stop(now + duration);

    this.spinNodes = { osc, fmLfo, filterLfo, gainNode };
  }

  stopSpin() {
    if (this.spinNodes) {
      try {
        const now = this.ctx.currentTime;
        this.spinNodes.gainNode.gain.cancelScheduledValues(now);
        this.spinNodes.gainNode.gain.exponentialRampToValueAtTime(0.0001, now + 0.05);
        
        const nodes = this.spinNodes;
        setTimeout(() => {
          try {
            nodes.osc.stop();
            nodes.fmLfo.stop();
            nodes.filterLfo.stop();
          } catch(e){}
        }, 60);
      } catch (e) {}
      this.spinNodes = null;
    }
  }

  playLand() {
    if (!this.enabled) return;
    this.init();
    const ctx = this.ctx;
    const now = ctx.currentTime;

    // 1. Principal High Frequency metallic strike
    const ping1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    ping1.type = 'sine';
    ping1.frequency.setValueAtTime(1050, now); // high clear ring

    gain1.gain.setValueAtTime(0.15, now);
    gain1.gain.exponentialRampToValueAtTime(0.0001, now + 0.55); // long decay ring

    // 2. Secondary detuned oscillator to create realistic metallic roughness
    const ping2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    ping2.type = 'sine';
    ping2.frequency.setValueAtTime(1450, now);

    gain2.gain.setValueAtTime(0.09, now);
    gain2.gain.exponentialRampToValueAtTime(0.0001, now + 0.35); // shorter decay

    // 3. Impact bottom-end low thud
    const thud = ctx.createOscillator();
    const gainThud = ctx.createGain();
    thud.type = 'triangle';
    thud.frequency.setValueAtTime(120, now);
    thud.frequency.exponentialRampToValueAtTime(20, now + 0.12);

    gainThud.gain.setValueAtTime(0.24, now);
    gainThud.gain.exponentialRampToValueAtTime(0.0001, now + 0.14);

    // Connections
    ping1.connect(gain1);
    gain1.connect(ctx.destination);

    ping2.connect(gain2);
    gain2.connect(ctx.destination);

    thud.connect(gainThud);
    gainThud.connect(ctx.destination);

    // Trigger
    ping1.start(now);
    ping2.start(now);
    thud.start(now);

    ping1.stop(now + 0.6);
    ping2.stop(now + 0.4);
    thud.stop(now + 0.2);
  }
}

// App State Controller
const state = {
  selectedDenom: '10',
  isAnimating: false,
  soundEnabled: true,
  vibrationEnabled: true,
  shakeEnabled: false,
  animSpeed: 'realistic', // 'realistic' or 'fast'
  hasMotionPermission: false
};

// UI Cache selectors
const coinContainer = document.getElementById('coinContainer');
const coin = document.getElementById('coin');
const coinHeads = document.getElementById('coinHeads');
const coinTails = document.getElementById('coinTails');
const coinShadow = document.getElementById('coinShadow');
const resultContainer = document.getElementById('resultContainer');
const resultBadge = document.getElementById('resultBadge');
const tossBtn = document.getElementById('tossBtn');
const vibeIndicator = document.getElementById('vibeIndicator');
const vibeText = document.getElementById('vibeText');

// Options Panel UI elements
const settingsBtn = document.getElementById('settingsBtn');
const settingsOverlay = document.getElementById('settingsOverlay');
const closeSettingsBtn = document.getElementById('closeSettingsBtn');
const vibrationToggle = document.getElementById('vibrationToggle');
const soundToggle = document.getElementById('soundToggle');
const shakeToggle = document.getElementById('shakeToggle');
const speedRealistic = document.getElementById('speedRealistic');
const speedFast = document.getElementById('speedFast');

// Initialize Synthesizer
const sound = new SoundGenerator();

// Cryptographically Secure Fair Toss generator
function getCryptographicFlip() {
  const buf = new Uint8Array(1);
  window.crypto.getRandomValues(buf);
  return (buf[0] % 2 === 0) ? 'HEADS' : 'TAILS';
}

// Update DOM elements representing the coin sides based on choice
function updateCoinDesign(denom) {
  const config = COIN_CONFIGS[denom];
  if (!config) return;
  
  // Set heads content & style class with real PNGs
  coinHeads.innerHTML = `<img src="${config.headsImg}" alt="Heads" class="coin-img" /><div class="metallic-reflection"></div>`;
  coinTails.innerHTML = `<img src="${config.tailsImg}" alt="Tails" class="coin-img" /><div class="metallic-reflection"></div>`;
  
  // Update class lists for custom shadows and preview
  coinHeads.className = `coin-face coin-heads is-${config.colorClass}`;
  coinTails.className = `coin-face coin-tails is-${config.colorClass}`;
  
  // Apply specific variables
  if (config.colorClass.includes('gold')) {
    coin.style.setProperty('--coin-face-bg', 'var(--gold-primary)');
    coin.style.setProperty('--coin-front-color', '#4A3203');
    coin.style.setProperty('--coin-back-color', '#4A3203');
  } else if (config.colorClass.includes('silver')) {
    coin.style.setProperty('--coin-face-bg', 'var(--silver-primary)');
    coin.style.setProperty('--coin-front-color', '#3A3A3C');
    coin.style.setProperty('--coin-back-color', '#3A3A3C');
  } else {
    // Bimetallic sets
    coin.style.setProperty('--coin-face-bg', 'transparent');
    coin.style.setProperty('--coin-front-color', '#3A3A3C');
    coin.style.setProperty('--coin-back-color', '#3A3A3C');
  }
}

// Perform Haptics Pattern
function triggerVibration(patternType) {
  if (!state.vibrationEnabled || !navigator.vibrate) return;

  if (patternType === 'start') {
    // Short buzz on flip start
    navigator.vibrate(15);
  } else if (patternType === 'land') {
    // Double heavy impact bounce pattern
    navigator.vibrate([35, 40, 20, 15]);
  }
}

// Smooth dynamic physics rotation loop via requestAnimationFrame
function animateCoin(result, callback) {
  state.isAnimating = true;
  tossBtn.disabled = true;
  tossBtn.classList.add('pressed');
  
  // Clear any existing badges
  resultBadge.classList.remove('visible');

  // Animation constants based on speed setting
  const isFast = state.animSpeed === 'fast';
  const tossDuration = isFast ? 800 : 1900; // Realistic is 1.9s, Fast is 0.8s
  const spinFlips = isFast ? 5 : 11;
  const maxHeight = isFast ? -140 : -220; // Y offset travel

  // Establish target degrees
  const endSideAngle = result === 'HEADS' ? 0 : 180;
  const targetRx = (spinFlips * 360) + endSideAngle;
  
  // Dynamic random wobble offsets
  const wobbleX = (Math.random() - 0.5) * 80;
  const wobbleY = (Math.random() - 0.5) * 60;
  
  // Web Audio trigger
  sound.playSpin(tossDuration / 1000);
  triggerVibration('start');

  const startTimestamp = performance.now();

  function easeInOutQuint(x) {
    return x < 0.5 ? 16 * x * x * x * x * x : 1 - Math.pow(-2 * x + 2, 5) / 2;
  }

  function frame(now) {
    const elapsed = now - startTimestamp;
    let t = elapsed / tossDuration;
    
    if (t > 1) t = 1;

    // Core Eased Progress
    const tEased = easeInOutQuint(t);

    // 1. Rotation variables
    const rx = tEased * targetRx;
    // wobble peaking at 0.5, returning to 0 at 1
    const wFactor = Math.sin(t * Math.PI);
    const ry = wFactor * (wobbleY + Math.sin(t * 12 * Math.PI) * 15);
    const rz = wFactor * (wobbleX + Math.cos(t * 10 * Math.PI) * 10);
    
    // 2. Translation & Scale Height Profile
    // standard height arcs
    const heightFactor = Math.sin(t * Math.PI);
    const ty = heightFactor * maxHeight;
    // slight size increase as it comes closer to camera
    const scale = 1 + (heightFactor * 0.25);

    // 3. Motion blur based on current rate of change
    // Maximum in the middle, zero at ends
    const blur = Math.pow(Math.sin(t * Math.PI), 2) * 5;

    // 4. Dynamic reflection position shifts based on rotation
    const reflectionX = (rx % 360) / 3.6;
    const reflectionY = (ry + 90) * 0.55;

    // 5. Update CSS custom properties
    coin.style.setProperty('--coin-rx', `${rx}deg`);
    coin.style.setProperty('--coin-ry', `${ry}deg`);
    coin.style.setProperty('--coin-rz', `${rz}deg`);
    coin.style.setProperty('--coin-ty', `${ty}px`);
    coin.style.setProperty('--coin-sc', scale);
    coin.style.setProperty('--coin-blur', `${blur}px`);
    
    // Reflect onto reflections
    document.querySelectorAll('.metallic-reflection').forEach(el => {
      el.style.setProperty('--reflection-pos', `${reflectionX}% ${reflectionY}%`);
    });

    // 6. Shadow dynamics (stretches, fades, and blurs)
    const shadowScale = 1 + (heightFactor * 0.35);
    const shadowOpacity = 0.8 - (heightFactor * 0.5);
    const shadowBlur = 6 + (heightFactor * 14);

    coinShadow.style.setProperty('--shadow-scale', shadowScale);
    coinShadow.style.setProperty('--shadow-opacity', shadowOpacity);
    coinShadow.style.setProperty('--shadow-blur', `${shadowBlur}px`);

    if (t < 1) {
      requestAnimationFrame(frame);
    } else {
      // Main spin complete, proceed to bounce landing
      triggerBounce();
    }
  }

  // Bounce Landing Simulation
  function triggerBounce() {
    sound.stopSpin();
    sound.playLand();
    triggerVibration('land');
    
    // Pulse rings
    const rings = document.querySelector('.glow-rings');
    rings.classList.add('pulsing');
    setTimeout(() => rings.classList.remove('pulsing'), 800);

    const bounceStart = performance.now();
    const bounceDuration = 350; // ms
    const baseRx = endSideAngle; // 0 or 180

    function bounceFrame(now) {
      const elapsed = now - bounceStart;
      const tBounce = elapsed / bounceDuration;
      
      if (tBounce >= 1) {
        // Stop animation
        coin.style.setProperty('--coin-rx', `${baseRx}deg`);
        coin.style.setProperty('--coin-ry', '0deg');
        coin.style.setProperty('--coin-rz', '0deg');
        coin.style.setProperty('--coin-ty', '0px');
        coin.style.setProperty('--coin-sc', '1');
        coin.style.setProperty('--coin-blur', '0px');
        
        coinShadow.style.setProperty('--shadow-scale', '1');
        coinShadow.style.setProperty('--shadow-opacity', '0.8');
        coinShadow.style.setProperty('--shadow-blur', '6px');

        state.isAnimating = false;
        tossBtn.disabled = false;
        tossBtn.classList.remove('pressed');
        if (callback) callback();
      } else {
        // Damped sine bounce height curve
        const bounceHeight = -10 * Math.sin(tBounce * Math.PI) * Math.exp(-tBounce * 3);
        // Subtle impact tilt wobble settling
        const tilt = 5 * Math.sin(tBounce * Math.PI * 3.5) * Math.exp(-tBounce * 3.5);
        
        coin.style.setProperty('--coin-rx', `${baseRx + (result === 'HEADS' ? tilt : -tilt)}deg`);
        coin.style.setProperty('--coin-ty', `${bounceHeight}px`);
        coin.style.setProperty('--coin-blur', '0px');

        const sFactor = 1 - (bounceHeight / -10) * 0.1;
        coinShadow.style.setProperty('--shadow-scale', sFactor);
        coinShadow.style.setProperty('--shadow-opacity', 0.8 + (bounceHeight / 10) * 0.25);
        coinShadow.style.setProperty('--shadow-blur', `${6 + (bounceHeight / -10) * 3}px`);
        
        requestAnimationFrame(bounceFrame);
      }
    }
    requestAnimationFrame(bounceFrame);
  }

  requestAnimationFrame(frame);
}

// Trigger Toss logic
function triggerToss() {
  if (state.isAnimating) return;
  
  // Decide results cryptographically
  const result = getCryptographicFlip();
  
  animateCoin(result, () => {
    // Reveal glass badge result
    resultBadge.textContent = result;
    resultBadge.className = 'result-badge'; // reset
    resultBadge.classList.add('visible', result === 'HEADS' ? 'heads-theme' : 'tails-theme');
    
    // Auto fade-out after 5 seconds
    setTimeout(() => {
      if (!state.isAnimating) {
        resultBadge.classList.remove('visible');
      }
    }, 5000);
  });
}

// Local Storage configurations
function loadSettings() {
  const savedVibe = localStorage.getItem('vibration');
  const savedSound = localStorage.getItem('sound');
  const savedShake = localStorage.getItem('shake');
  const savedSpeed = localStorage.getItem('speed');
  const savedDenom = localStorage.getItem('denom');
  
  if (savedVibe !== null) {
    state.vibrationEnabled = savedVibe === 'true';
    vibrationToggle.checked = state.vibrationEnabled;
  }
  if (savedSound !== null) {
    state.soundEnabled = savedSound === 'true';
    soundToggle.checked = state.soundEnabled;
    sound.enabled = state.soundEnabled;
  }
  if (savedShake !== null) {
    state.shakeEnabled = savedShake === 'true';
    shakeToggle.checked = state.shakeEnabled;
    if (state.shakeEnabled) registerShakeListener();
  }
  if (savedSpeed !== null) {
    state.animSpeed = savedSpeed;
    if (savedSpeed === 'fast') speedFast.checked = true;
    else speedRealistic.checked = true;
  }
  if (savedDenom !== null) {
    state.selectedDenom = savedDenom;
    document.querySelectorAll('.coin-opt').forEach(opt => {
      opt.classList.toggle('active', opt.dataset.denom === savedDenom);
    });
  }
  
  // Update indicator text
  updateVibeIndicatorText();
}

function saveSetting(key, val) {
  localStorage.setItem(key, val);
}

function updateVibeIndicatorText() {
  if (state.vibrationEnabled && navigator.vibrate) {
    vibeText.textContent = "Will vibrate on result";
    vibeIndicator.style.opacity = '0.85';
  } else {
    vibeText.textContent = "Vibration disabled / unsupported";
    vibeIndicator.style.opacity = '0.4';
  }
}

// Shake Motion detection
let lastX = null, lastY = null, lastZ = null;
const SHAKE_THRESHOLD = 15; // m/s2 velocity shift trigger

function handleShakeMotion(e) {
  if (state.isAnimating) return;
  
  const acc = e.accelerationIncludingGravity || e.acceleration;
  if (!acc) return;
  
  const { x, y, z } = acc;
  if (x === null || y === null || z === null) return;
  
  if (lastX !== null) {
    const deltaX = Math.abs(x - lastX);
    const deltaY = Math.abs(y - lastY);
    const deltaZ = Math.abs(z - lastZ);
    
    if (deltaX > SHAKE_THRESHOLD || deltaY > SHAKE_THRESHOLD || deltaZ > SHAKE_THRESHOLD) {
      triggerToss();
    }
  }
  
  lastX = x;
  lastY = y;
  lastZ = z;
}

function registerShakeListener() {
  window.addEventListener('devicemotion', handleShakeMotion, true);
}

function unregisterShakeListener() {
  window.removeEventListener('devicemotion', handleShakeMotion, true);
}

// Request Device Motion permissions for iOS Safari
async function requestShakePermissions() {
  if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
    try {
      const permissionState = await DeviceMotionEvent.requestPermission();
      if (permissionState === 'granted') {
        state.hasMotionPermission = true;
        return true;
      }
    } catch (e) {
      console.log('DeviceMotion permission request error:', e);
    }
    return false;
  }
  return true; // Implicitly granted on Android/Desktops
}

// Event Bindings
document.addEventListener('DOMContentLoaded', () => {
  loadSettings();
  updateCoinDesign(state.selectedDenom);
  
  // Coin select triggers
  document.querySelectorAll('.coin-opt').forEach(btn => {
    btn.addEventListener('click', () => {
      if (state.isAnimating) return;
      const denom = btn.dataset.denom;
      
      // Update UI active styling
      document.querySelectorAll('.coin-opt').forEach(opt => opt.classList.remove('active'));
      btn.classList.add('active');
      
      // Save state
      state.selectedDenom = denom;
      saveSetting('denom', denom);
      
      // Render
      updateCoinDesign(denom);
      
      // Gentle selection tap vibration
      if (state.vibrationEnabled && navigator.vibrate) {
        navigator.vibrate(8);
      }
    });
  });

  // Action Click triggers
  tossBtn.addEventListener('click', triggerToss);
  coinContainer.addEventListener('click', triggerToss);

  // Keyboard accessibility
  coinContainer.addEventListener('keydown', (e) => {
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault();
      triggerToss();
    }
  });

  // Settings Panel transitions
  settingsBtn.addEventListener('click', () => {
    settingsOverlay.classList.add('visible');
  });

  closeSettingsBtn.addEventListener('click', () => {
    settingsOverlay.classList.remove('visible');
  });

  settingsOverlay.addEventListener('click', (e) => {
    if (e.target === settingsOverlay) {
      settingsOverlay.classList.remove('visible');
    }
  });

  // Settings Toggles
  vibrationToggle.addEventListener('change', (e) => {
    state.vibrationEnabled = e.target.checked;
    saveSetting('vibration', state.vibrationEnabled);
    updateVibeIndicatorText();
    
    if (state.vibrationEnabled && navigator.vibrate) {
      navigator.vibrate(15);
    }
  });

  soundToggle.addEventListener('change', (e) => {
    state.soundEnabled = e.target.checked;
    sound.enabled = state.soundEnabled;
    saveSetting('sound', state.soundEnabled);
    
    if (state.soundEnabled) {
      sound.init();
      sound.playLand();
    }
  });

  shakeToggle.addEventListener('change', async (e) => {
    const checked = e.target.checked;
    if (checked) {
      const granted = await requestShakePermissions();
      if (granted) {
        state.shakeEnabled = true;
        registerShakeListener();
        saveSetting('shake', true);
      } else {
        // Denied - revert toggle
        e.target.checked = false;
        state.shakeEnabled = false;
        saveSetting('shake', false);
      }
    } else {
      state.shakeEnabled = false;
      unregisterShakeListener();
      saveSetting('shake', false);
    }
  });

  // Animation speed Segmented Control triggers
  speedRealistic.addEventListener('change', (e) => {
    if (e.target.checked) {
      state.animSpeed = 'realistic';
      saveSetting('speed', 'realistic');
    }
  });

  speedFast.addEventListener('change', (e) => {
    if (e.target.checked) {
      state.animSpeed = 'fast';
      saveSetting('speed', 'fast');
    }
  });

  // Setup sound init hooks on first interactive event
  const initUserInteractions = ['click', 'touchstart', 'keydown'];
  const resumeAudioCtx = () => {
    sound.init();
    initUserInteractions.forEach(type => {
      document.removeEventListener(type, resumeAudioCtx);
    });
  };
  initUserInteractions.forEach(type => {
    document.addEventListener(type, resumeAudioCtx);
  });
});
