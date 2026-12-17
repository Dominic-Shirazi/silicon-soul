/* <silicon-soul>: embed the Silicon Soul planet with one tag. MIT licence (see LICENSE).
 *
 *   <script src="silicon-soul.js"></script>
 *   <silicon-soul shape="circle" preset="retro-pixel" style="width:320px;height:320px"></silicon-soul>
 *
 * Attributes (all optional):
 *   src     URL of sphere.html (default: sphere.html next to this script)
 *   shape   circle | octagon | none        built-in CSS mask (you can also mask the element yourself)
 *   bg      set to "1" (or present with no value) for the black backdrop; transparent by default
 *   preset  default | retro-pixel | ice-lattice | violet-orbit | emerald-grid, or a preset saved in that origin
 *   skin    layer skins, e.g. "arc:bundle surface:hex"  (layers: arc, inner, floater, surface, oc)
 *   palette a palette name, e.g. "Ice"
 *   params  any other query options, e.g. "dist=4.6&server=0"
 *
 * Methods:
 *   el.event(type, data)       task, task_start, task_end, speak, voice, think, idle, alert, spin, io, proc, bolt, grow
 *   el.voice(level | [lo, lomid, himid, hi])   live speech level 0..1, or 4 band levels (call ~20 times a second)
 *   el.metrics({ cpu, ram, gpu, vram, net_kbps, cores: [..] })   system load 0..1, drives the motion
 *   el.preset(name)
 * Messages sent before the page is ready are queued. Event 'ready' fires on the element when it is running.
 */
(() => {
  if (customElements.get('silicon-soul')) return;
  const HERE = (document.currentScript && document.currentScript.src) || location.href;
  const SKIN_Q = { arc: 'skin_arc', inner: 'skin_inner', floater: 'skin_floater', surface: 'skin_surface', oc: 'skin_oc', outerSurface: 'skin_oc' };

  class SiliconSoul extends HTMLElement {
    static get observedAttributes() { return ['src', 'shape', 'bg', 'preset', 'skin', 'palette', 'params']; }
    constructor() {
      super();
      this._queue = []; this._ready = false;
      const root = this.attachShadow({ mode: 'open' });
      root.innerHTML = '<style>:host{display:block;position:relative;width:300px;height:300px;contain:strict}' +
        'iframe{position:absolute;inset:0;width:100%;height:100%;border:0;background:transparent;color-scheme:normal}</style>';
      this._frame = document.createElement('iframe');
      this._frame.setAttribute('title', 'Silicon Soul');
      this._frame.setAttribute('allowtransparency', 'true');
      root.appendChild(this._frame);
      this._onMsg = e => {
        const d = e.data;
        if (e.source !== this._frame.contentWindow || !d || d.source !== 'silicon-soul' || d.type !== 'ready') return;
        this._ready = true; for (const m of this._queue.splice(0)) this._post(m);
        this.dispatchEvent(new CustomEvent('ready'));
      };
    }
    connectedCallback() { addEventListener('message', this._onMsg); this._load(); }
    disconnectedCallback() { removeEventListener('message', this._onMsg); }
    attributeChangedCallback() { if (this.isConnected) this._load(); }

    _url() {
      const u = new URL(this.getAttribute('src') || 'sphere.html', this.hasAttribute('src') ? location.href : HERE);
      const q = u.searchParams;
      q.set('ui', '0');
      const bg = this.getAttribute('bg');
      q.set('bg', bg === null || bg === '0' || bg === 'false' ? '0' : '1');
      for (const k of ['shape', 'preset', 'palette']) { const v = this.getAttribute(k); if (v) q.set(k, v); }
      for (const part of (this.getAttribute('skin') || '').split(/[\s,;]+/)) {
        const [layer, name] = part.split(/[:=]/); if (layer && name && SKIN_Q[layer]) q.set(SKIN_Q[layer], name);
      }
      for (const [k, v] of new URLSearchParams(this.getAttribute('params') || '')) q.set(k, v);
      return u.href;
    }
    _load() {
      const url = this._url(); if (this._frame.src === url) return;
      this._ready = false; this._frame.src = url;
    }
    _post(m) {
      const msg = { source: 'silicon-soul', ...m };
      if (!this._ready) { this._queue.push(msg); if (this._queue.length > 200) this._queue.shift(); return; }
      const o = new URL(this._frame.src).origin;
      this._frame.contentWindow.postMessage(msg, o === 'null' ? '*' : o);
    }
    event(type, data = {}) { this._post({ type: 'event', event: String(type), data }); }
    voice(v) { this._post(Array.isArray(v) ? { type: 'voice', bands: v.map(Number) } : { type: 'voice', level: Number(v) }); }
    metrics(obj) { this._post({ type: 'metrics', metrics: obj }); }
    preset(name) { this._post({ type: 'preset', name: String(name) }); }
  }
  customElements.define('silicon-soul', SiliconSoul);
})();
