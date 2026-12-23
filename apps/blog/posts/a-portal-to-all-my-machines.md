---
title: A small VPS, a TP-Link ER605, and one page to reach all my machines
description: How my personal access portal works. A cloud VPS is the hub, no web ports are open, my home network is routed into Tailscale, and I went through a few dashboards before settling on Termix.
date: 2026-12-23
tags: [homelab, self-hosting, tailscale, cloudflare, docker, networking]
---

I wanted a single web page I could open from anywhere and get into all my machines: a terminal, their files, their containers, my Windows desktop. The hub is a small cloud VPS. My home network stays where it is, with nothing forwarded into it.

Below is how it fits together, including the things I tried and dropped and the compromises I'm living with.

![How it fits together today](/images/a-portal-to-all-my-machines/big-picture.webp)

A quick note on names. **rylai** is the VPS, **rigwarl** is a TP-Link ER605 router running OpenWrt, **TITAN** is my Windows desktop, **lanaya** is my Mac and **santa** is a ThinkPad P15 running Fedora.

## What I was after

It had to work from any browser, even on a machine I don't own, with no inbound web ports on either the VPS or my house. Media and downloads had to stay on TITAN, with the VPS getting a private path to them. And I wanted to be able to rebuild the whole thing, so compose files and notes live in a private Git repo and state sits on its own disk.

## The base layer

The VPS is a small Arm machine running Ubuntu. I split its storage into a system disk I can throw away and a data disk that holds application state, Docker's storage and containerd's image store. Docker depends on that mount. If the data disk is missing, Docker doesn't start, and I'd much rather have that than have it quietly come up empty on the system disk.

I manage it over SSH, Docker included, through an `ssh://` Docker context. The Docker API is never exposed on the network. For long-running terminal sessions I use Tern with its public relay turned off, so its traffic stays on my own private network. OMP runs on the VPS too.

## Getting in without open ports

The usual way to do this is a reverse proxy like Caddy listening on 80 and 443. I went with Cloudflare Tunnel instead. A `cloudflared` container dials out to Cloudflare, and requests come back down that connection. Sign-in starts at Cloudflare Access, which only lets my identity through.

![The first portal: Cloudflare in front, nothing published on the VPS](/images/a-portal-to-all-my-machines/first-portal.webp)

This puts a login at the edge, in front of whatever login each app has. The price is that the web side now depends on Cloudflare, so I kept SSH as a separate way in.

## Joining the VPS to my home network

My ISP blocks a lot of sites, so I wanted Jackett on the VPS while Sonarr and qBittorrent stayed at home. For that, each side has to be able to reach the other.

rigwarl handles this. It's a TP-Link ER605 v2 that I flashed with OpenWrt. It sits behind my main router and works as a switch, a DNS ad blocker and a Tailscale **subnet router**, advertising my home subnet to the tailnet. The VPS can reach machines at home without any of them running Tailscale.

![A terminal on the ER605, opened from the portal](/images/a-portal-to-all-my-machines/portal-rigwarl.webp)

That takes care of VPS to home. For home to VPS I could install Tailscale on every device, add a route on each PC, or add one route on the main router. I picked the last.

### One static route

All Tailscale addresses come from `100.64.0.0/10`, so the main router only has to learn one thing:

| Destination | Mask | Gateway | Interface |
| --- | --- | --- | --- |
| `100.64.0.0` | `255.192.0.0` | `10.10.1.101` (ER605) | LAN |

![What a packet from TITAN to the VPS does now](/images/a-portal-to-all-my-machines/routing.webp)

I tried it with a single address first and then widened it to the whole range.

![The first version of the route, for just the VPS's Tailscale address](/images/a-portal-to-all-my-machines/router-static-route.webp)

Now every device in the house can reach the tailnet with nothing installed on it. The ER605 doesn't have to be the gateway, and ordinary internet traffic never goes through it.

It does cost something. Anything on my LAN can reach whatever I publish on the VPS's private address. The VPS can also open connections into my house, so if someone compromised it, my home machines would be exposed. And traffic between a PC and the ER605 is plain LAN traffic, because Tailscale only encrypts from the router onwards.

Stricter tailnet access rules would fix the second problem, and running Tailscale on individual PCs would fix the third. For now I've accepted all three.

## Jackett, and where its traffic comes from

I tried an SSH tunnel and Tailscale Serve for Jackett before just publishing it on the VPS's Tailscale address. That was the simplest of the three, since the network already handles access control.

Cloudflare's bot challenge was harder. FlareSolverr passed a test at home and timed out on the VPS. When I ran the same browser on the VPS but sent its traffic out through my home connection, it passed. So the problem was the network the traffic was leaving from, and the Arm build was fine.

Sending everything through home would have brought the ISP blocks back. [TRAWL](https://github.com/germondai/trawl) implements the same API as FlareSolverr and gets through from the VPS where FlareSolverr didn't, so I swapped that one component and left the network alone.

![Where the solver fits](/images/a-portal-to-all-my-machines/solver.webp)

Some sites still time out. TRAWL also has an MCP endpoint, which my coding agents use to read web pages.

## Container managers were the wrong tool

I started with Portainer, had a look at [Komodo](https://komo.do/), and then moved to Arcane for its Git-backed compose files and an agent on TITAN.

After using it I realised these tools manage containers, and what I wanted was a way into machines. The TITAN agent also ran in Docker Desktop, so it went offline whenever Docker was closed, and the VPS only had a handful of containers to manage in the first place. A launch page with a tile per service wouldn't have helped either. I needed a gateway.

## Termix

[Termix](https://github.com/Termix-SSH/Termix) puts SSH terminals, a file manager, Docker controls and remote desktop into one web app, and it runs on Arm. It took Arcane's place behind the same tunnel and Access policy.

What sold me is that it has no agent. A machine only needs SSH or its built-in remote desktop, with nothing extra running.

![The portal's dashboard, with all five machines](/images/a-portal-to-all-my-machines/portal-dashboard.webp)

A gateway holds the keys to everything, so I kept this one tight. It has its own SSH key, which I can revoke per machine without touching my personal one. Getting in takes two logins, Cloudflare Access and then Termix, and a passkey is required. It runs only the plugins I need, none of which edit firewalls.

From there I can work with Docker on the VPS and browse its files:

![Docker on the VPS, from the portal](/images/a-portal-to-all-my-machines/portal-docker.webp)

![The file manager, browsing the VPS](/images/a-portal-to-all-my-machines/portal-files.webp)

Files on TITAN go over SFTP instead of SMB. Termix can't sign SMB traffic, and I wasn't going to turn signing off across my network to suit one client. Remote desktop uses each system's own protocol: RDP for Windows and GNOME, and Apple's screen sharing for the Mac. Windows works. The other two are configured, but I haven't tried them yet.

## What's exposed

![Who can reach what](/images/a-portal-to-all-my-machines/exposure.webp)

Each service gets the narrowest reach that still lets it work. The only public thing is SSH, with keys only, and it's there as the break-glass path. The portal is reachable through the tunnel, behind authentication. Everything else is private, bound to the Tailscale address and never to `0.0.0.0`.

Some of those private services have no authentication of their own. The network boundary is all that protects them, and because of the static route, my whole house is inside it.

I control exposure with the provider's firewall, Tailscale and each container's bind address. I leave the host firewall alone, since Docker and Tailscale manage their own rules there.

## A shared code graph

The newest addition is [SpannerCG](https://github.com/cloudspannerecosystem/spannercg), which indexes repositories into a graph my coding agents can query. Its database, Spanner Omni, runs on the VPS, and all three of my computers share it, so a repo indexed on one shows up on the others. Google doesn't list Arm as supported, but it runs.

## Where it stands

The portal, the tunnel, Jackett, TRAWL and Spanner Omni are running on the VPS. Nothing deploys automatically. I still need to tighten what the VPS can reach at home, back up the portal's data and test a full reboot.

## What I took from it

Figure out early whether you want to manage services or get into machines, because those call for different tools.

I'd take a subnet router and one static route over installing a VPN client everywhere, as long as you're OK with how much that opens up.

Test from wherever the workload is going to run, since a datacenter address gets treated differently from a home one. And an outbound tunnel saves you from opening web ports, but you still need the app's own login.
