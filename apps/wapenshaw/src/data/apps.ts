// The apps in the hall, from left to right. The page, the names on the wall and the list for
// search engines all come from here.

export interface App {
	/** Its address on the page (#farpane) and its class in the styles. */
	id: string
	/** Its pictures in src/assets are named after this. */
	pictures: string
	name: string
	/** Under its name on the wall. */
	short: string
	/** Beside its weapon. */
	line: string
	text: string
	/** Said instead of a download, before the link. */
	status?: string
	url: string
	link: string
	weapon: string
	window: string
	/** For search engines. */
	search: { description: string; systems: string }
}

export const apps: App[] = [
	{
		id: 'farpane',
		pictures: 'farpane',
		name: 'Farpane',
		short: 'Control your Mac from Windows or Linux',
		line: 'Control your Mac from Windows or Linux.',
		text: 'It uses the Screen Sharing built into macOS, so you install nothing on the Mac.',
		status: 'Coming soon for Windows and Linux',
		url: 'https://farpane.wapenshaw.dev',
		link: "Go to Farpane's page",
		weapon:
			"A steel spear. Its head is Farpane's icon: a window with the sun setting over water.",
		window: "Farpane's window, with a Mac's screens open in it.",
		search: {
			description:
				'Controls a Mac from Windows or Linux with the Screen Sharing built into macOS. Coming soon.',
			systems: 'Windows, Linux',
		},
	},
	{
		id: 'nuprint',
		pictures: 'nuprint',
		name: 'NuPrint',
		short: 'Print to a pocket Bluetooth printer',
		line: 'Print from your computer to a pocket Bluetooth printer.',
		text: 'Notes, pictures and PDF pages, from Windows, macOS or Linux. No phone app, no pairing, no printer driver.',
		url: 'https://nuprint.app',
		link: 'Go to nuprint.app',
		weapon:
			"A halberd. Its blade is a torn slip of paper with the heart from NuPrint's icon.",
		window:
			"NuPrint's window: a note on the left, and the paper it will print on the right.",
		search: {
			description:
				'Prints notes, pictures and PDF pages from a computer to a pocket Bluetooth printer.',
			systems: 'Windows, macOS, Linux',
		},
	},
	{
		id: 'ocb-inspector',
		pictures: 'ocb',
		name: 'OCB Inspector',
		short: 'See inside MSI overclocking profiles',
		line: "See what's inside an MSI overclocking profile.",
		text: 'Open an .ocb file with the BIOS that saved it, and compare its settings with the BIOS defaults. For Windows and Linux. Your files stay on your computer.',
		url: 'https://ocb.wapenshaw.dev',
		link: "Go to OCB Inspector's page",
		weapon:
			"A war hammer. Its head is OCB Inspector's icon: a chip under a magnifying glass.",
		window:
			"OCB Inspector's window: a list of BIOS settings with their saved and default values.",
		search: {
			description:
				'Shows the settings inside an MSI overclocking profile and compares them with the BIOS defaults.',
			systems: 'Windows, Linux',
		},
	},
]
