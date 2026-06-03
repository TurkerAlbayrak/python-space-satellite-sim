import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --- FİZİKSEL SABİTLER ---
G = 6.67430e-11      # Evrensel yerçekimi sabiti (m^3 kg^-1 s^-2)
M_earth = 5.972e24   # Dünya'nın kütlesi (kg)
R_earth = 6371000    # Dünya'nın yarıçapı (metre)

class ControllableSatellite:
    def __init__(self, name, altitude, color='cyan'):
        self.name = name
        self.color = color
        
        # Başlangıç konumu (Yerden belirlenen yükseklikte, X ekseninde)
        r_mag = R_earth + altitude
        self.r = np.array([r_mag, 0.0, 0.0], dtype=float)
        
        # Çembersel yörünge için gereken kusursuz hız formülü: v = sqrt(G * M / r)
        v_mag = np.sqrt(G * M_earth / r_mag)
        self.v = np.array([0.0, v_mag, 2000.0], dtype=float) # 3D etki için biraz z hızı
        
        # Geçmiş konum kayıtları (Yörünge izi)
        self.x_history, self.y_history, self.z_history = [], [], []
        self.is_destroyed = False
        self.status_message = "Yörüngede Stabil"

    def update_physics(self, dt):
        if self.is_destroyed:
            return

        distance = np.linalg.norm(self.r)
        
        # Dünya'ya çarpma kontrolü
        if distance <= R_earth:
            self.is_destroyed = True
            self.status_message = "💥 DÜNYAYA ÇARPTI!"
            self.v = np.array([0.0, 0.0, 0.0])
            return

        # Kaçış hızı kontrolü (Yörüngeden çıkıp uzayda kaybolma)
        v_escape = np.sqrt(2 * G * M_earth / distance)
        if np.linalg.norm(self.v) >= v_escape:
            self.status_message = "🌌 KAÇIŞ HIZINA ULAŞTI (Yörüngeden Çıktı)"
        else:
            self.status_message = "Yörüngede Stabil"

        # Yerçekimi İvmesi: a = - (G * M / r^3) * r
        acceleration = - (G * M_earth / (distance**3)) * self.r
        
        # Hız ve Konum Güncelleme (Euler-Cromer)
        self.v += acceleration * dt
        self.r += self.v * dt
        
        # İzi kaydet
        self.x_history.append(self.r[0])
        self.y_history.append(self.r[1])
        self.z_history.append(self.r[2])

    def apply_thrust(self, direction, amount=300):
        """Kullanıcı komutu ile uyduya anlık hız (Delta-V) ekler"""
        if self.is_destroyed:
            return
            
        if direction == "UP":     # Hız yönünde (Yörüngeyi büyütür)
            v_dir = self.v / np.linalg.norm(self.v)
            self.v += v_dir * amount
        elif direction == "DOWN": # Hızın tersi yönünde (Fren yapar, yörüngeyi küçültür)
            v_dir = self.v / np.linalg.norm(self.v)
            self.v -= v_dir * amount
        elif direction == "IN":   # Dünya'nın merkezine doğru itiş
            r_dir = self.r / np.linalg.norm(self.r)
            self.v -= r_dir * amount

# --- SİMÜLASYON AYARLARI ---
dt = 20  # Her fizik adımında geçecek saniye (Daha hassas hesaplama için düşürüldü)
sat = ControllableSatellite("Yörünge Aracı-1", altitude=2000000, color='lime') # 2000 km yükseklik

# --- GÖRSELLEŞTİRME VE MATPLOTLIB KURULUMU ---
fig = plt.figure(figsize=(12, 8))
fig.patch.set_facecolor('#0d0f12')

# Left: 3D Uzay Grafiği
ax_3d = fig.add_subplot(121, projection='3d')
ax_3d.set_facecolor('#0d0f12')

# Right: Canlı Veri / Telemetri Paneli
ax_text = fig.add_subplot(122)
ax_text.set_facecolor('#13171c')
ax_text.axis('off')

# 3D Dünya Küresi Oluşturma
u, v = np.linspace(0, 2 * np.pi, 25), np.linspace(0, np.pi, 25)
x_earth = R_earth * np.outer(np.cos(u), np.sin(v))
y_earth = R_earth * np.outer(np.sin(u), np.sin(v))
z_earth = R_earth * np.outer(np.ones(np.size(u)), np.cos(v))
ax_3d.plot_surface(x_earth, y_earth, z_earth, color='#1d4ed8', alpha=0.5, edgecolor='#3b82f6', linewidth=0.5)

# Uydu Çizim Elemanları
sat_point, = ax_3d.plot([], [], [], marker='o', color=sat.color, markersize=8, label=sat.name)
sat_trail, = ax_3d.plot([], [], [], color=sat.color, alpha=0.6, linestyle='-', linewidth=1.5)

# Grafik Sınırları
limit = 1.5e7
ax_3d.set_xlim([-limit, limit])
ax_3d.set_ylim([-limit, limit])
ax_3d.set_zlim([-limit, limit])
ax_3d.axis('off')
ax_3d.set_title("🚀 KONTROL EDİLEBİLİR YÖRÜNGE SİMÜLATÖRÜ", color='white', fontsize=12, pad=20)

# Canlı Yazı Alanı Tanımlama
telemetry_text = ax_text.text(0.05, 0.95, "", transform=ax_text.transAxes, color='white', 
                              fontsize=11, fontfamily='monospace', verticalalignment='top')

# --- KLAVYE KONTROLÜ ---
def on_key(event):
    if event.key == "up":
        sat.apply_thrust("UP")
    elif event.key == "down":
        sat.apply_thrust("DOWN")
    elif event.key == "left":
        sat.apply_thrust("IN")

fig.canvas.mpl_connect('key_press_event', on_key)

# --- ANİMASYON DÖNGÜSÜ ---
def animate(frame):
    # Ekranın akıcı olması ama fiziğin geri kalmaması için kare başına 15 alt-adım hesapla
    for _ in range(15):
        sat.update_physics(dt)
        
    # Anlık hesaplama verileri
    distance_from_center = np.linalg.norm(sat.r)
    altitude_km = (distance_from_center - R_earth) / 1000
    velocity_kms = np.linalg.norm(sat.v) / 1000
    
    # 3D Grafik Güncelleme
    if not sat.is_destroyed:
        sat_point.set_data([sat.r[0]], [sat.r[1]])
        sat_point.set_3d_properties([sat.r[2]])
    else:
        sat_point.set_data([], [])
        sat_point.set_3d_properties([])
        
    sat_trail.set_data(sat.x_history, sat.y_history)
    sat_trail.set_3d_properties(sat.z_history)
    
    # Sağ Panel Canlı Telemetri Yazısı
    panel_info = (
        f"📊 TELEMETRİ VERİLERİ\n"
        f"----------------------------------------\n"
        f"🛰️ Uydu Adı      : {sat.name}\n"
        f"🌍 İrtifa (Yerden): {altitude_km:,.2f} km\n"
        f"⚡ Anlık Hız     : {velocity_kms:.3f} km/s\n"
        f"📍 Konum [X,Y,Z] : [{sat.r[0]/1000:,.0f}, {sat.r[1]/1000:,.0f}, {sat.r[2]/1000:,.0f}] km\n"
        f"📢 Durum         : {sat.status_message}\n\n"
        f"----------------------------------------\n"
        f"🎮 YÖRÜNGE KONTROL PANELİ (KLAVYE)\n"
        f"----------------------------------------\n"
        f" [↑ Yön Tuşu]   : İleri İtiş (Hızlan & Yörüngeyi Büyüt)\n"
        f" [↓ Yön Tuşu]   : Retrograde / Fren (Yavaşla & Alçal)\n"
        f" [← Yön Tuşu]   : Radial In (Dünyaya Doğru İt)\n\n"
        f"💡 İPUCU: Fren tuşuna (↓) arka arkaya basarak\n"
        f"uydunun hızını düşür ve Dünya'ya düşüşünü izle!"
    )
    telemetry_text.set_text(panel_info)
    
    return sat_point, sat_trail, telemetry_text

# Animasyonu tetikle
ani = FuncAnimation(fig, animate, interval=30, blit=False, cache_frame_data=False)
plt.tight_layout()
plt.show()