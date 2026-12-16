# Tailscale : accès distant au labo

> **Réalisé par :** Florent

Technicien : Younes. Date : 9 décembre 2026.

## Ce qu'on a fait

Deux conteneurs LXC dans le VLAN 10 servent de « subnet routers » Tailscale. Ils annoncent les réseaux `192.168.10.0/24` à `192.168.50.0/24`. Rien n'est installé sur host1 et host2.

| Conteneur | Hôte | ID | IP |
|---|---|---|---|
| `ts-router` | host1 | 110 | `192.168.10.40` |
| `ts-router2` | host2 | 111 | `192.168.10.41` |

Si l'un tombe, l'autre prend le relais.

## Configuration

**1. Créer le conteneur** (Shell de host1 ; pour host2, ID 111, nom `ts-router2`, IP `.41`)

```bash
pct create 110 local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
  --hostname ts-router --cores 1 --memory 256 --swap 0 \
  --rootfs local-zfs:2 --unprivileged 1 --features nesting=1 --onboot 1 \
  --nameserver 10.255.255.200 --searchdomain g8.fr \
  --net0 name=eth0,bridge=vmbr1,tag=10,ip=192.168.10.40/24,gw=192.168.10.253
```

**2. Autoriser `/dev/net/tun`** (nécessaire à Tailscale), puis démarrer

```bash
cat >> /etc/pve/lxc/110.conf <<'EOF'
lxc.cgroup2.devices.allow: c 10:200 rwm
lxc.mount.entry: /dev/net/tun dev/net/tun none bind,create=file
EOF
pct start 110
```

**3. Installer Tailscale et annoncer les réseaux** (dans le conteneur : `pct enter 110`)

```bash
apt-get update && apt-get install -y curl
mkdir -p --mode=0755 /usr/share/keyrings
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.noarmor.gpg | tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.tailscale-keyring.list | tee /etc/apt/sources.list.d/tailscale.list
apt-get update && apt-get install -y tailscale
echo 'net.ipv4.ip_forward = 1' > /etc/sysctl.d/99-tailscale.conf
sysctl -p /etc/sysctl.d/99-tailscale.conf
tailscale up --advertise-routes=192.168.10.0/24,192.168.20.0/24,192.168.30.0/24,192.168.40.0/24,192.168.50.0/24
```

`tailscale up` affiche un lien de connexion : l'ouvrir avec le bon compte (tailnet du labo).

**4. Console web Tailscale** (pour chaque routeur)

- *Edit route settings* : cocher les 5 réseaux.
- *Disable key expiry*.

**5. Sur un PC (Linux)**

```bash
sudo tailscale set --accept-routes
```

## Utilisation

Depuis chez soi, on utilise les adresses du VLAN 10 (pas `10.202.96.x`, qui n'existe qu'à l'IUT) :

- host1 : `https://192.168.10.11:8006`
- host2 : `https://192.168.10.12:8006`
- SSH : `ssh root@192.168.10.11`

## Résultat

- Ping et accès aux hôtes OK via `tailscale0`.
- Test de bascule : arrêt du CT 110, le ping a repris au bout d'environ 16 s via `ts-router2`.

## Retrait

```bash
pct stop 110 && pct destroy 110     # sur host1
pct stop 111 && pct destroy 111     # sur host2
```

Puis supprimer les deux machines dans la console Tailscale.
