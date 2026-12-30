/** Shown under the project cards: every app, on its own site */
export const APPS_URL = 'https://wapenshaw.dev'

/**
 * Personal projects for the Garage, top to bottom. The same apps are on
 * wapenshaw.dev in the same order (apps/wapenshaw/src/data/apps.ts), so change
 * both.
 */
export type Project = {
	name: string
	status: string
	/** Shipped projects get the green label */
	shipped?: boolean
	line: string
	stack: string[]
	/** The project's own website */
	site: string
	/** owner/name of a public repo; its latest release is added to `status` */
	repo?: string
	/** Slug of a post about it on the blog (apps/blog/posts) */
	post?: string
	/** The app's front screen, then its other important ones; the card has room for three */
	screens: Screen[]
}

export type Screen = {
	/**
	 * The whole window, in public/garage. Each picture is there four times:
	 * `<file>-light.webp` and `<file>-dark.webp`, and both again 640px wide,
	 * ending in `-640.webp`.
	 */
	file: string
	caption: string
	/** Size of the large picture */
	width: number
	height: number
}

export const projects: Project[] = [
	{
		name: 'Farpane',
		status: 'Coming soon',
		line: 'Control a Mac from Windows or Linux. It uses Screen Sharing, so you install nothing on the Mac.',
		stack: ['Rust', 'GPUI'],
		site: 'https://farpane.wapenshaw.dev',
		screens: [
			{
				file: 'farpane-home',
				caption: 'Your Macs and their screens',
				width: 1438,
				height: 931,
			},
			{
				file: 'farpane-session',
				caption: 'Connected to a Mac, with the toolbar open',
				width: 1600,
				height: 938,
			},
			{
				file: 'farpane-settings',
				caption: 'Settings for each Mac',
				width: 1438,
				height: 931,
			},
		],
	},
	{
		name: 'NuPrint',
		status: 'Shipped',
		shipped: true,
		line: 'Print notes, pictures and PDFs from a computer to a pocket Bluetooth printer. No phone app.',
		stack: ['Rust', 'GPUI', 'Bluetooth LE'],
		site: 'https://nuprint.app',
		repo: 'wapenshaw/nuprint',
		post: 'nuprint-printing-without-the-phone-app',
		screens: [
			{
				file: 'nuprint-note',
				caption: 'Write a note and see it on the paper',
				width: 1582,
				height: 1241,
			},
			{
				file: 'nuprint-picture',
				caption: 'Print a picture, shaded for thermal paper',
				width: 1582,
				height: 1241,
			},
			{
				file: 'nuprint-settings',
				caption: 'Pick a theme, a colour and an icon',
				width: 1582,
				height: 1241,
			},
		],
	},
	{
		name: 'OCB Inspector',
		status: 'Shipped',
		shipped: true,
		line: 'See what’s inside an MSI overclocking profile, beside the BIOS defaults.',
		stack: ['Rust', 'Tauri 2'],
		site: 'https://ocb.wapenshaw.dev',
		repo: 'wapenshaw/ocb-inspector',
		screens: [
			{
				file: 'ocb-inspect',
				caption: 'Every saved setting beside its BIOS default',
				width: 1600,
				height: 1000,
			},
			{
				file: 'ocb-compare',
				caption: 'What differs between two profiles',
				width: 1600,
				height: 1000,
			},
			{
				file: 'ocb-browse',
				caption: 'Browse a BIOS without a profile',
				width: 1600,
				height: 1000,
			},
		],
	},
]
