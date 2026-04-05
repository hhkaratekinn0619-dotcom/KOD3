#!/usr/bin/env python
# coding: utf-8

# In[1]:


gorevler = {
    'A': 3,
    'B': 2,
    'C': 4,
    'D': 2,
    'E': 1,
    'F': 3
}

bagli = {
    'A': [],
    'B': ['A'],
    'C': ['A'],
    'D': ['B'],
    'E': ['B', 'C'],
    'F': ['D', 'E']
}

ardil = {}
for g in gorevler:
    ardil[g] = []
for g in bagli:
    for o in bagli[g]:
        ardil[o].append(g)

def agirlik(g, gezilen=None):
    if gezilen is None:
        gezilen = set()
    gezilen.add(g)
    s = gorevler[g]
    for a in ardil[g]:
        if a not in gezilen:
            s += agirlik(a, gezilen.copy())
    return s

puan = {}
for g in gorevler:
    puan[g] = agirlik(g)

sirali = sorted(puan.items(), key=lambda x: -x[1])
sira = [g for g, _ in sirali]

bitmis = []
istasyonlar = []
aktif = []
sure = 0
limit = 6

def hazir(g):
    return all(b in bitmis for b in bagli[g])

while sira:
    i = 0
    while i < len(sira):
        g = sira[i]
        if hazir(g):
            if sure + gorevler[g] <= limit:
                aktif.append(g)
                sure += gorevler[g]
                bitmis.append(g)
                sira.pop(i)
            else:
                break
        else:
            i += 1
    istasyonlar.append(aktif)
    aktif = []
    sure = 0

print("Montaj Hattı Görev Dağılımı\n")
for i, ist in enumerate(istasyonlar, 1):
    print(f"{i}. İstasyon:", ", ".join(ist))

toplam_sure = sum(gorevler[g] for g in gorevler)
verim = (toplam_sure / (len(istasyonlar) * limit)) * 100

print(f"\nİstasyon Sayısı: {len(istasyonlar)}")
print(f"Toplam Görev Süresi: {toplam_sure}")
print(f"Hat Verimliliği: %{verim:.2f}")


# In[2]:


# Görevleri doğrudan burada tanımlıyoruz
tasks = {
    "A": {"süre": 10, "önceki": []},         # Görev A: süresi 10 saniye, önce gelen görev yok
    "B": {"süre": 5, "önceki": ["A"]},       # Görev B: süresi 5 saniye, A'dan sonra yapılabilir
    "C": {"süre": 7, "önceki": ["A"]},       # Görev C: süresi 7 saniye, A'dan sonra yapılabilir
    "D": {"süre": 3, "önceki": ["B", "C"]},  # Görev D: süresi 3 saniye, B ve C tamamlanmalı
    "E": {"süre": 6, "önceki": ["D"]}        # Görev E: süresi 6 saniye, D'den sonra
}

cycle_time = 12  # Her istasyonun maksimum çalışabileceği süre (saniye cinsinden)

# Her görev için pozisyonel ağırlığı hesaplayan fonksiyon (öncelik + bağımlı görevler)
def hesapla_agirlik(task_id, tasks, cache={}):
    if task_id in cache:                 # Daha önce hesaplandıysa, tekrar hesaplamadan döndür
        return cache[task_id]
    süre = tasks[task_id]["süre"]        # Görevin süresini al
    # Bu görevden sonra yapılacak görevleri bul
    sonraki = [k for k, v in tasks.items() if task_id in v["önceki"]]
    # Ağırlık = kendi süresi + sonraki görevlerin ağırlığı
    toplam = süre + sum(hesapla_agirlik(t, tasks, cache) for t in sonraki)
    cache[task_id] = toplam              # Hesaplanan sonucu cache'e kaydet
    return toplam

# Her görev için ağırlıkları hesapla
agirliklar = {task: hesapla_agirlik(task, tasks) for task in tasks}

# Görevleri ağırlıklarına göre azalan sırayla sırala
sirali_gorevler = sorted(agirliklar, key=agirliklar.get, reverse=True)

# İstasyonları oluşturmak için başlangıç tanımları
stations = []             # Tüm istasyonlar
current_station = []      # Şu anki istasyonun görevleri
current_time = 0          # Şu anki istasyonun toplam süresi
tamamlanan = set()        # Tamamlanmış görevler

# Bir görevin önceki görevleri tamamlanmış mı diye kontrol eder
def oncekiler_tamam(g):
    return all(g2 in tamamlanan for g2 in tasks[g]["önceki"])

# Sıralanmış görevleri tek tek değerlendirerek istasyonlara yerleştir
for g in sirali_gorevler:
    s = tasks[g]["süre"]              # Görevin süresini al
    if not oncekiler_tamam(g):        # Eğer önceki görevler bitmemişse, geç
        continue
    if current_time + s <= cycle_time:  # Eğer istasyona sığarsa
        current_station.append(g)       # Şu istasyona ekle
        current_time += s               # Süreyi güncelle
        tamamlanan.add(g)               # Bu görevi tamamlandı olarak işaretle
    else:
        stations.append(current_station)  # Mevcut istasyonu ekle
        current_station = [g]             # Yeni istasyon başlat
        current_time = s                  # Yeni süreyı başlat
        tamamlanan.add(g)                 # Görevi tamamlandı olarak işaretle

# Son istasyon eklenmemişse onu da ekle
if current_station:
    stations.append(current_station)

# Tablo başlığı
print("\n📦 MONTAJ HATTI GÖREV DAĞILIMI\n")
print("╔══════════════╦════════════════════════╦════════════╗")
print("║  İstasyon No ║     Görevler           ║  Toplam Süre ║")
print("╠══════════════╬════════════════════════╬════════════╣")

# Her istasyonu satır satır yazdır
for i, st in enumerate(stations):
    ad = f"İstasyon {i+1}"                               # İstasyon numarası
    g_list = ", ".join(st)                               # Görevleri virgülle ayır
    toplam_s = sum(tasks[g]["süre"] for g in st)         # İstasyon toplam süresi
    print(f"║ {ad:<12} ║ {g_list:<22} ║ {toplam_s:^10}s ║")  # Tablo satırı

# Tablo sonu
print("╚══════════════╩════════════════════════╩════════════╝")

# Hat verimliliğini hesapla
toplam_sure = sum(tasks[g]["süre"] for g in tasks)         # Tüm görevlerin toplam süresi
toplam_istasyon = len(stations)                            # İstasyon sayısı
efficiency = (toplam_sure / (toplam_istasyon * cycle_time)) * 100  # Verim formülü

# Sonuçları yazdır
print(f"\n🔢 Toplam İstasyon Sayısı : {toplam_istasyon}")
print(f"⏱ Toplam Görev Süresi   : {toplam_sure}s")
print(f"📏 Cycle Time             : {cycle_time}s")
print(f"📈 Line Efficiency        : %{efficiency:.2f}")


# In[ ]:




