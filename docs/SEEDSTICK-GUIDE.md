# Seedstick guide

Seedstick is the minimal starter seed for Agent OS. Agent OS is a separate project from CurrenTek.

Seedstick is a minimal seed. It carries only enough program to verify its own files, grow a local runtime, accept owner commands, learn a skill after the owner inspects it, and copy itself to an empty folder when the owner confirms.

It stays isolated. The seed program never opens a network connection. It never writes a disk. USB writing is a separate host step.

The same seed runs on Linux, Windows, and macOS, including Apple silicon, because the seed is Python 3 and the standard library. A bootable thumb drive uses Alpine Linux and is for PC hardware. An Apple silicon Mac runs the seed directly, or runs Alpine inside a virtual machine.

## What you need

| Host | Prerequisite | Where to get it |
| --- | --- | --- |
| Linux, macOS, Windows | Python 3.9 or newer | Already on many Linux and Mac systems. Windows: https://www.python.org/downloads/windows/ |
| Linux or macOS download step | `curl` and `sha256sum` or `shasum` | Included with the OS, or install curl |
| PC thumb drive | A USB stick of 2 GB or larger, and the Alpine standard ISO for that PC | Downloaded by the fetch script |
| Mac virtual machine, optional | UTM or another VM app, plus the Alpine ISO that matches the Mac CPU | https://mac.getutm.app/ and the fetch script |

Alpine files used by this guide are version 3.25.1, released 15 December 2026. Hashes are in `seedstick/host/SHA256SUMS`.

## Step 1. Get the seed

Copy the `seedstick` folder onto the computer you are using. On this workspace it is already present.

## Step 2. Download and check the prerequisites

Linux or macOS:

```sh
sh seedstick/host/fetch-prerequisites.sh
```

The script downloads into `cache/` and checks every file against the recorded SHA-256 hash. If a hash fails, delete that file and run the script again.

Windows, in PowerShell, from the repository root:

```powershell
New-Item -ItemType Directory -Force cache | Out-Null
$base = "https://dl-cdn.alpinelinux.org/alpine/v3.25/releases"
Invoke-WebRequest "$base/x86_64/alpine-standard-3.25.1-x86_64.iso" -OutFile "cache/alpine-standard-3.25.1-x86_64.iso"
Get-FileHash "cache/alpine-standard-3.25.1-x86_64.iso" -Algorithm SHA256
```

The Windows hash must equal:

```text
13057c3b790989a1a37a7543818545152a78d6eb7e90c8cbe7b48e98fc19fbc9
```

For an ARM PC, use the aarch64 standard ISO and hash `81f50cab6bf7737a24e5fcac660d70fac1109f713d00856997177f8d3e37cd45`.

## Step 3. Start the seed on the computer

Linux:

```sh
sh seedstick/host/linux-start.sh verify
sh seedstick/host/linux-start.sh grow
sh seedstick/host/linux-start.sh
```

macOS, Intel or Apple silicon:

```sh
sh seedstick/host/macos-start.sh verify
sh seedstick/host/macos-start.sh grow
sh seedstick/host/macos-start.sh
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File seedstick/host/windows-start.ps1 verify
powershell -ExecutionPolicy Bypass -File seedstick/host/windows-start.ps1 grow
powershell -ExecutionPolicy Bypass -File seedstick/host/windows-start.ps1
```

The last command opens the owner shell. Type `help`.

## Step 4. Owner commands

```text
status
verify
grow
skills
inspect hello
learn hello
run hello
net
replicate-token
replicate --to /path/to/empty-folder --confirm TOKEN
quit
```

`grow` checks the genome hashes and writes a local runtime under `seedstick/var/`. `learn` installs a skill only after `inspect`. A skill that asks for network access is refused. `replicate` copies the seed only to an empty folder, and only with the one-time token.

## Step 5. Add a skill later

Create `seedstick/skills/inbox/my-skill/skill.json` and `run.py`.

`skill.json` example:

```json
{
  "name": "my-skill",
  "version": "1",
  "summary": "What this skill does",
  "entry": "run.py",
  "network": false
}
```

Then:

```sh
python3 seedstick/seedstick.py inspect my-skill
python3 seedstick/seedstick.py learn my-skill
python3 seedstick/seedstick.py run my-skill
```

After adding or changing a seed file, rebuild the genome and check it:

```sh
python3 seedstick/pack.py
python3 seedstick/seedstick.py verify
```

## Step 6. Put Alpine on a thumb drive for a PC

This step erases the USB stick. List disks first and use only the stick you intend to erase.

Linux:

```sh
lsblk -o NAME,SIZE,MODEL,TRAN
sh seedstick/host/write-usb-linux.sh cache/alpine-standard-3.25.1-x86_64.iso /dev/sdX
```

Replace `/dev/sdX` with the USB device, not a partition, and not the internal disk. The script asks you to type that device path again, then requires sudo before `dd` runs.

macOS, when the stick will boot a PC:

```sh
diskutil list
sh seedstick/host/write-usb-macos.sh cache/alpine-standard-3.25.1-x86_64.iso /dev/diskN
```

Windows: the PowerShell helper lists the disk and asks for confirmation. It then stops and tells you to write the confirmed ISO with a tool such as Rufus, so a script cannot pick the wrong disk.

Boot the PC from that USB. Alpine standard starts a minimal Linux system. Log in as `root` with an empty password on the live image, then set a root password before doing anything else.

## Step 7. Put the seed on that live system

The live Alpine session forgets files at reboot unless you add storage. For a first isolated run:

1. Boot the Alpine USB with the network cable unplugged and Wi-Fi unused.
2. Copy the `seedstick` folder onto a second USB stick formatted on your normal computer, or onto the live session if you have attached storage.
3. Install Python if the live image does not already have it. That install needs the Alpine package media or a network you choose to enable for that one step.
4. Run `python3 seedstick/seedstick.py verify` and then `grow`.

A live image is isolated from the PC's installed Windows or Linux disk only while you leave that internal disk unmounted. Mount an internal disk only when you intend to.

## Step 8. Apple silicon and Intel Macs

An Apple silicon Mac does not boot the Alpine PC USB. Use one of these paths:

1. Run Seedstick directly on macOS with `macos-start.sh`. The seed state stays in `seedstick/var/`.
2. Create a virtual machine in UTM. On Apple silicon, attach `cache/alpine-virt-3.25.1-aarch64.iso` or the aarch64 standard ISO. On an Intel Mac, use the x86_64 ISO. Install Alpine inside the VM if you want a persistent guest, then copy the `seedstick` folder into the guest and run the same verify and grow commands.

The virtual machine stays isolated from the Mac disk when you do not share folders.

## Step 9. Reproduce the seed

On a grown seed:

```sh
python3 seedstick/seedstick.py replicate-token
python3 seedstick/seedstick.py replicate --to /path/to/empty-folder --confirm TOKEN
```

The copy contains the seed files and `genome.json`. Start it with its own bootstrap. Grow it there. It does not copy itself again unless that copy's owner asks.

To reproduce onto a second thumb drive, write Alpine to that drive with the host USB step, then copy the seed folder onto it. The seed will not select or erase a drive.

## Step 10. Safety checks

- `verify` must print `seed ok` before `grow`.
- `net` must print `isolated`.
- A changed seed file must make `verify` fail.
- `replicate` must fail without the current token.
- Keep the first USB write limited to a stick whose contents you can afford to erase.

## What was downloaded and checked on the build machine

These Alpine 3.25.1 files were downloaded and matched the published SHA-256 values:

- `alpine-minirootfs-3.25.1-x86_64.tar.gz`
- `alpine-minirootfs-3.25.1-aarch64.tar.gz`
- `alpine-virt-3.25.1-x86_64.iso`
- `alpine-virt-3.25.1-aarch64.iso`
- `alpine-standard-3.25.1-x86_64.iso`
- `alpine-standard-3.25.1-aarch64.iso`

They are kept out of git because of size. Run the fetch script on your own machine to download them again.
