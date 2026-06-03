import asyncio
import random
import time
import json

# --- SİMÜLASYON AYARLARI ---
SAT_NAME = "TURKSAT-6A_MINI"
ORBIT_ALTITUDE_KM = 35786  # Yer sabit yörünge yüksekliği
LIGHT_SPEED_KMS = 299792   # Işık hızı (km/s)

# Sinyalin uzayda gidip gelme süresi (Mesafe / Işık Hızı)
# Gerçekçi olması için tek yönlü gecikmeyi hesaplıyoruz (~0.12 saniye)
SIGNAL_DELAY = ORBIT_ALTITUDE_KM / LIGHT_SPEED_KMS 

PACKET_LOSS_CHANCE = 0.15  # %15 ihtimalle paket atmosferde kaybolabilir (Kötü hava koşulu)

class Satellite:
    """Uyduyu ve onun iç durumunu (Telemetri) temsil eden sınıf"""
    def __init__(self):
        self.battery = 100.0
        self.temperature = 22.5
        self.solar_panel_status = "ON"
        self.packet_counter = 0

    def update_telemetry(self):
        """Uydunun sistem verilerini zamanla rastgele değiştirir"""
        self.packet_counter += 1
        
        # Güneş paneli ve batarya döngüsü simülasyonu
        if self.battery > 20:
            self.battery -= random.uniform(0.1, 0.5)
        else:
            self.solar_panel_status = "CHARGING"
            self.battery += random.uniform(0.5, 1.0)
            
        if self.battery >= 100:
            self.battery = 100.0
            self.solar_panel_status = "ON"

        # Sıcaklık dalgalanması (-150 ile +150 arası uzay sıcaklığı yerine uydu içi termal kontrol)
        self.temperature += random.uniform(-0.8, 0.8)
        self.temperature = max(15.0, min(35.0, self.temperature)) # Güvenli aralıkta tut

    def generate_packet(self):
        """Yer istasyonuna gönderilecek JSON paketini hazırlar"""
        self.update_telemetry()
        packet = {
            "satellite_id": SAT_NAME,
            "packet_id": self.packet_counter,
            "timestamp": time.time(),
            "telemetry": {
                "battery_level": round(self.battery, 2),
                "internal_temp_c": round(self.temperature, 2),
                "solar_panels": self.solar_panel_status,
                "altitude_km": ORBIT_ALTITUDE_KM
            }
        }
        return json.dumps(packet)


async def satellite_transmitter(queue: asyncio.Queue, sat: Satellite):
    """Uydu tarafı: Sürekli uzaydan yere veri paketleri yayınlar"""
    print(f"📡 [UYDU] {SAT_NAME} sistemleri başlatıldı. Yörünge: {ORBIT_ALTITUDE_KM} km.")
    print(f"📡 [UYDU] Sinyal tek yönlü gecikmesi: {SIGNAL_DELAY:.4f} saniye olarak hesaplandı.\n")
    
    while True:
        # Her 2 saniyede bir yeni telemetri paketi üret ve gönder
        await asyncio.sleep(2.0)
        packet_data = sat.generate_packet()
        
        # Veri uzay boşluğuna bırakılıyor (Kuyruğa ekleniyor)
        # Gerçek fiziksel gecikmeyi simüle etmek için burada bekletiyoruz
        print(f"🚀 [UYDU] >> Paket #{sat.packet_counter} uzay boşluğuna fırlatıldı. Yere doğru ilerliyor...")
        
        # Asenkron olarak gecikmeyi ve yere ulaşmayı tetikle
        asyncio.create_task(simulate_space_channel(queue, packet_data))

async def simulate_space_channel(queue: asyncio.Queue, packet_data: str):
    """Uzay Kanalı: Atmosfer ve mesafe etkilerini simüle eder"""
    # 1. Uzay mesafesinden kaynaklı gecikme (Signal Delay)
    await asyncio.sleep(SIGNAL_DELAY)
    
    # 2. Atmosferik gürültü / Paket kaybı (Packet Loss)
    if random.random() < PACKET_LOSS_CHANCE:
        data = json.loads(packet_data)
        print(f"💥 [KANAL] X Paket #{data['packet_id']} atmosferik gürültü nedeniyle KAYBOLDU! (Sinyal Koptu)")
        return
        
    # Paket sağ salim yer istasyonunun antenine ulaştı
    await queue.put(packet_data)

async def ground_station_receiver(queue: asyncio.Queue):
    """Yer İstasyonu tarafı: Uydudan gelen paketleri yakalar ve işler"""
    print("🌍 [YER İSTASYONU] Antenler uydudan gelecek sinyaller için hizalandı. Dinleniyor...\n")
    print("-" * 75)
    
    while True:
        # Kuyrukta paket belirene kadar asenkron olarak bekle
        packet_data = await queue.get()
        arrival_time = time.time()
        
        # JSON verisini çöz
        data = json.loads(packet_data)
        telemetry = data["telemetry"]
        
        # Gerçek gecikmeyi hesapla (Ulaşma zamanı - Gönderilme zamanı)
        actual_delay = arrival_time - data["timestamp"]
        
        # Ekrana Şık Bir Telemetri Arayüzü Bas
        print(f"🛰️ [YER İSTASYONU] << YENİ SİNYAL ALINDI!")
        print(f"    📦 Paket No     : {data['packet_id']}")
        print(f"    ⏳ Ölçülen Gecikme: {actual_delay:.4f} saniye (Işık Hızı Yaklaşımı)")
        print(f"    🔋 Batarya Durumu : %{telemetry['battery_level']}")
        print(f"    🌡️ Uydu İçi Sıcaklık: {telemetry['internal_temp_c']} °C")
        print(f"    ☀️ Güneş Panelleri: {telemetry['solar_panels']}")
        print("-" * 75)
        
        queue.task_done()

async def main():
    # Uydu ile Yer İstasyonu arasındaki "Uzay Boşluğunu" simüle eden asenkron veri kuyruğu
    space_channel_queue = asyncio.Queue()
    
    # Uydu nesnesini oluştur
    my_satellite = Satellite()
    
    # İki görevi de (Gönderici ve Alıcı) aynı anda eşzamanlı çalıştır
    await asyncio.gather(
        satellite_transmitter(space_channel_queue, my_satellite),
        ground_station_receiver(space_channel_queue)
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Simülasyon kullanıcı tarafından sonlandırıldı. İletişim kesildi.")