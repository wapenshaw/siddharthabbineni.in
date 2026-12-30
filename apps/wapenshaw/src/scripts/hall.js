// The page works without this file: every weapon is a plain link to its section.
// This adds the walk up to a weapon, turning it by hand, and the fire.

{
	const calm = matchMedia('(prefers-reduced-motion: reduce)')
	const hall = document.getElementById('hall')
	const room = hall.querySelector('.room')
	const belt = document.querySelector('.belt')
	const links = [...hall.querySelectorAll('li a')]
	const names = links.map((a) => a.hash.slice(1))
	const label = (name) =>
		links[names.indexOf(name)].querySelector('b').textContent
	document.documentElement.classList.add('js')

	// ---- Turning a weapon: 72 views, 5 degrees apart, on 6 sheets of 4 by 3 ----
	const COUNT = 72,
		REST = 5,
		ACROSS = 4,
		DOWN = 3,
		EACH = ACROSS * DOWN
	class Turntable {
		constructor(section) {
			this.box = section.querySelector('.weapon')
			this.still = this.box.querySelector('img')
			this.angle = REST
			this.speed = 0
			this.box.addEventListener('pointerdown', (e) => {
				if (!this.ready) {
					return
				}
				this.box.setPointerCapture(e.pointerId)
				this.held = {
					x: e.clientX,
					angle: this.angle,
					last: e.clientX,
					time: e.timeStamp,
				}
				this.speed = 0
				this.run = null
			})
			this.box.addEventListener('pointermove', (e) => {
				if (!this.held) {
					return
				}
				this.angle = this.held.angle + (e.clientX - this.held.x) / 7
				const passed = Math.max(1, e.timeStamp - this.held.time)
				this.speed = (e.clientX - this.held.last) / 7 / passed
				this.held.last = e.clientX
				this.held.time = e.timeStamp
				this.draw()
			})
			const drop = () => {
				if (!this.held) {
					return
				}
				this.held = null
				if (!calm.matches && Math.abs(this.speed) > 0.005) {
					this.coast()
				}
			}
			this.box.addEventListener('pointerup', drop)
			this.box.addEventListener('pointercancel', drop)
		}
		load() {
			this.loading ??= Promise.all(
				this.box.dataset.sheets.split(' ').map((sheet) => {
					const picture = new Image()
					picture.src = sheet
					return picture.decode().then(() => picture)
				})
			)
				.then((sheets) => {
					this.sheets = sheets
					this.canvas = Object.assign(document.createElement('canvas'), {
						width: sheets[0].width / ACROSS,
						height: sheets[0].height / DOWN,
					})
					this.canvas.setAttribute('aria-hidden', 'true')
					this.pen = this.canvas.getContext('2d')
					this.draw()
					this.box.append(this.canvas)
					this.box.classList.add('turns')
					this.ready = true
				})
				.catch(() => {
					this.loading = null
				}) // The still picture stays.
			return this.loading
		}
		draw() {
			const at = Math.round(((this.angle % COUNT) + COUNT) % COUNT) % COUNT
			if (at === this.shown) {
				return
			}
			this.shown = at
			const { width, height } = this.canvas
			const cell = at % EACH
			this.pen.clearRect(0, 0, width, height)
			this.pen.drawImage(
				this.sheets[Math.floor(at / EACH)],
				(cell % ACROSS) * width,
				Math.floor(cell / ACROSS) * height,
				width,
				height,
				0,
				0,
				width,
				height
			)
		}
		animate(step) {
			const run = {}
			this.run = run
			const tick = (now) => {
				if (this.run !== run) {
					return
				}
				run.start ??= now
				const going = step(now - run.start, now - (run.last ?? now))
				run.last = now
				this.draw()
				if (going) {
					requestAnimationFrame(tick)
				}
			}
			requestAnimationFrame(tick)
		}
		present() {
			const from = REST - 76,
				wait = 750,
				time = 1900 // Once round, from the way it hangs in the hall.
			this.angle = from
			this.draw()
			this.animate((t) => {
				const k = Math.min(1, Math.max(0, t - wait) / time)
				this.angle = from + (REST - from) * (1 - (1 - k) ** 3)
				return k < 1
			})
		}
		coast() {
			this.animate((_, dt) => {
				this.angle += this.speed * dt
				this.speed *= Math.exp(-dt / 420)
				return Math.abs(this.speed) > 0.002
			})
		}
	}
	const tables = Object.fromEntries(
		names.map((name) => [name, new Turntable(document.getElementById(name))])
	)
	for (const a of links) {
		const fetchAhead = () => tables[a.hash.slice(1)].load()
		a.addEventListener('pointerenter', fetchAhead)
		a.addEventListener('focus', fetchAhead)
	}

	// ---- Which weapon is down ----
	let open = null
	const show = async (first) => {
		const name = names.includes(location.hash.slice(1))
			? location.hash.slice(1)
			: null
		if (name === open && !first) {
			return
		}
		const before = open
		open = name
		for (const id of names) {
			const section = document.getElementById(id)
			section.classList.toggle('open', id === name)
			section.classList.toggle('swap', Boolean(before && name))
			section.inert = id !== name
			document.body.classList.toggle(`at-${id}`, id === (name ?? before))
		}
		document.body.classList.toggle('away', Boolean(name))
		hall.inert = Boolean(name)
		document.title = name ? `${label(name)} – Wapenshaw` : 'Wapenshaw'
		if (!name) {
			if (before) {
				links[names.indexOf(before)].focus({
					preventScroll: true,
					focusVisible: false,
				})
			}
			return
		}
		const at = names.indexOf(name)
		for (const [way, step] of [
			['prev', -1],
			['next', 1],
		]) {
			const other = names[(at + step + names.length) % names.length]
			const link = belt.querySelector(`.${way}`)
			link.hash = other
			link.textContent = label(other)
		}
		const section = document.getElementById(name)
		section.scrollTop = 0
		const heading = section.querySelector('h2')
		heading.tabIndex = -1
		heading.focus({ preventScroll: true, focusVisible: false })
		const table = tables[name]
		await table.load()
		if (open === name && table.ready && !calm.matches) {
			table.present()
		}
	}
	addEventListener('hashchange', () => show(false))
	addEventListener('keydown', (e) => {
		if (!open || e.altKey || e.ctrlKey || e.metaKey) {
			return
		}
		if (e.key === 'Escape') {
			location.hash = 'hall'
		}
		if (e.key === 'ArrowLeft') {
			belt.querySelector('.prev').click()
		}
		if (e.key === 'ArrowRight') {
			belt.querySelector('.next').click()
		}
	})

	// ---- On a phone: start at the middle weapon, and light the one in front of you ----
	const sideways = matchMedia('(max-aspect-ratio: 4/5)')
	const nearest = () => {
		const middle = innerWidth / 2
		const gap = (a) => {
			const r = a.getBoundingClientRect()
			return Math.abs(r.left + r.width / 2 - middle)
		}
		const near = links.reduce((a, b) => (gap(a) <= gap(b) ? a : b))
		for (const a of links) {
			a.classList.toggle('near', sideways.matches && a === near)
		}
	}
	const settle = () => {
		if (sideways.matches) {
			const a = links[Math.max(0, names.indexOf(open ?? names[1]))]
			room.scrollLeft = a.offsetLeft + a.offsetWidth / 2 - room.clientWidth / 2
		} else {
			room.scrollLeft = 0
		}
		nearest()
	}
	room.addEventListener('scroll', nearest, { passive: true })
	sideways.addEventListener('change', settle)

	// ---- Fire ----
	const vertex =
		'attribute vec2 p; varying vec2 v; void main() { v = p * .5 + .5; gl_Position = vec4(p, 0., 1.); }'
	const fragment = `
    precision highp float; varying vec2 v; uniform float t, seed;
    float hash(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
    float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
      return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 5; i++) { s += a * noise(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
    void main() {
      vec2 q = vec2((v.x - .5) * 2., v.y * 1.25 - .06);
      float up = clamp(q.y, 0., 1.2);
      float sway = (fbm(vec2(seed, t * .9)) - .5) * .5 * up;
      float warp = fbm(vec2(q.x * 2.6 + seed, q.y * 2.4 - t * 1.7)) - .5;
      float x = q.x + sway + warp * .75 * smoothstep(0., .7, up);
      float tongues = fbm(vec2(x * 4.2 + seed * 3., q.y * 1.9 - t * 2.5));
      float width = .60 * pow(max(0., 1. - up / 1.02), .62) * mix(.72, 1., smoothstep(-.02, .16, q.y));
      float body = 1. - smoothstep(width * .25, width + .02, abs(x));
      float heat = body * smoothstep(.12 + up * .42, .62 + up * .22, tongues + .30 * (1. - up));
      vec3 c = mix(vec3(.55, .06, .0), vec3(1., .36, .04), smoothstep(.05, .45, heat));
      c = mix(c, vec3(1., .82, .42), smoothstep(.45, 1., heat));
      c *= smoothstep(0., .35, heat) * smoothstep(.0, .11, v.y - .02 * cos(v.x * 22.));
      float lane = floor(v.x * 14.), speed = .22 + .25 * hash(vec2(lane, seed));
      float rise = fract(t * speed + hash(vec2(lane, seed + 3.)));
      vec2 spark = vec2((lane + .5 + .8 * sin(t * 2. + lane * 5.)) / 14., .22 + rise * .78);
      vec2 d = (v - spark) * vec2(1., 1.72);
      c += vec3(1., .45, .1) * smoothstep(.011, .0, length(d)) * (1. - rise) * step(.45, hash(vec2(lane, floor(t * speed + hash(vec2(lane, seed + 3.))))));
      gl_FragColor = vec4(c, 1.);
    }`
	const fires = [...hall.querySelectorAll('.fire')].flatMap((canvas, i) => {
		const gl = canvas.getContext('webgl', { alpha: false, antialias: false })
		if (!gl) {
			return []
		}
		canvas.width = 210
		canvas.height = 360
		const program = gl.createProgram()
		for (const [kind, source] of [
			[gl.VERTEX_SHADER, vertex],
			[gl.FRAGMENT_SHADER, fragment],
		]) {
			const shader = gl.createShader(kind)
			gl.shaderSource(shader, source)
			gl.compileShader(shader)
			gl.attachShader(program, shader)
		}
		gl.linkProgram(program)
		if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
			canvas.remove()
			return []
		}
		// biome-ignore lint/correctness/useHookAtTopLevel: WebGL, not React
		gl.useProgram(program)
		gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer())
		gl.bufferData(
			gl.ARRAY_BUFFER,
			new Float32Array([-1, -1, 3, -1, -1, 3]),
			gl.STATIC_DRAW
		)
		const corner = gl.getAttribLocation(program, 'p')
		gl.enableVertexAttribArray(corner)
		gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0)
		gl.viewport(0, 0, canvas.width, canvas.height)
		const dim = hall.querySelector(i ? '.dim.right' : '.dim.left')
		return [
			(t) => {
				gl.uniform1f(gl.getUniformLocation(program, 't'), t)
				gl.uniform1f(gl.getUniformLocation(program, 'seed'), 2.7 + i * 5.3)
				gl.drawArrays(gl.TRIANGLES, 0, 3)
				const flicker =
					Math.sin(t * 7.3 + i * 2) * Math.sin(t * 3.1 + i) * 0.5 +
					Math.sin(t * 13.7 + i * 4) * 0.25
				dim.style.opacity = (0.16 + 0.13 * flicker).toFixed(3)
			},
		]
	})
	const burn = (now) => {
		if (calm.matches || (!open && !document.hidden)) {
			for (const fire of fires) {
				fire(now / 1000 + 20)
			}
		}
		if (!calm.matches) {
			requestAnimationFrame(burn)
		}
	}
	requestAnimationFrame(burn)
	calm.addEventListener('change', () => requestAnimationFrame(burn))

	settle()
	show(true)
}
