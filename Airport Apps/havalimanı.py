import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog, simpledialog
import requests
import json
import folium
import webbrowser
from folium.plugins import MarkerCluster
import os
from ttkthemes import ThemedStyle


class AirportApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Havaalanı Bilgi Uygulaması")
        self.airports_data = None  # Havaalanı verilerini depolamak için bir değişken

        # ? GUI öğelerini oluşturmama yarayan kodlar
        self.create_widgets()

    def create_widgets(self):
        # TODO Ana çerçeve
        frame = ttk.Frame(self.root, padding="10", style="My.TFrame")
        frame.grid(column=0, row=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        #! Havaalanları tablosunu gösteren buton
        show_table_button = ttk.Button(
            frame,
            text="Havaalanları Tablosu",
            command=self.show_airports_table,
            style="My.TButton",
        )
        show_table_button.grid(column=0, row=0, sticky=tk.W, pady=5, padx=5)

        #! Havaalanlarını haritada gösteren buton
        show_map_button = ttk.Button(
            frame,
            text="Havaalanları Haritası",
            command=self.show_airports_map,
            style="My.TButton",
        )
        show_map_button.grid(column=1, row=0, sticky=tk.W, pady=5, padx=5)

        # TODO Havaalanı verilerini dosyadan okuyan buton
        read_file_button = ttk.Button(
            frame,
            text="Dosyadan Oku",
            command=self.read_airports_from_file,
            style="My.TButton",
        )
        read_file_button.grid(column=2, row=0, sticky=tk.W, pady=5, padx=5)

        # Havaalanlarının hava durumunu gösteren butonlarım
        weather_button = ttk.Button(
            frame, text="Hava Durumu", command=self.get_weather, style="My.TButton"
        )
        weather_button.grid(column=3, row=0, sticky=tk.W, pady=5, padx=5)

    def set_theme(self):
        # TODO ThemedStyle sınıfını kullanarak temayı ayarladığım fonksiyom
        style = ThemedStyle(self.root)
        style.set_theme("arc")  #! Farklı bir tema kullanabilirsiniz

        #! Buton renklerini ve class isimlerini değiştirdiğim ve uygulamasını yaptığım fonskiyonum
        style.configure(
            "My.TButton", background="#2196F3", foreground="black", font=("Arial", 10)
        )
        style.configure("My.TFrame", background="#E3F2FD")

    def read_airports_from_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json"), ("CSV Files", "*.csv")]
        )

        if file_path:
            try:
                # JSON dosyası okuma kodu
                if file_path.lower().endswith(".json"):
                    with open(file_path, "r", encoding="utf-8") as file:
                        self.havalimanı_data = json.load(file)

                    # Havaalanı verilerini içeren anahtar kontrolü
                    if "havaalanlari" in self.havalimanı_data:
                        messagebox.showinfo(
                            "Başarılı", "Havaalanı verileri başarıyla okundu."
                        )
                    else:
                        messagebox.showwarning(
                            "Uyarı",
                            "Havaalanı verileri bulunamadı veya uygun formatta değil.",
                        )
            except Exception as e:
                messagebox.showerror("Hata", f"Hata oluştu: {str(e)}")

    def show_airports_table(self):
        if self.havalimanı_data and "havaalanlari" in self.havalimanı_data:
            # Yeni bir pencere oluştur
            table_window = tk.Toplevel(self.root)
            table_window.title("Havaalanları Tablosu")

            # Tablo oluştur
            tree = ttk.Treeview(table_window)
            tree["columns"] = tuple(self.havalimanı_data["havaalanlari"][0].keys())

            # Sütun başlıklarını ayarla
            for col in tree["columns"]:
                tree.heading(col, text=col)
                tree.column(col, anchor="center", width=100)

            # Verileri tabloya ekle
            for data in self.havalimanı_data["havaalanlari"]:
                tree.insert("", "end", values=tuple(data.values()))

            tree.pack(expand=True, fill="both")
        else:
            messagebox.showinfo("Uyarı", "Havaalanı verileri bulunamadı veya boş.")

    def show_airports_map(self):
        if self.havalimanı_data and "havaalanlari" in self.havalimanı_data:
            # Yeni bir pencere oluştur
            map_window = tk.Toplevel(self.root)
            map_window.title("Havaalanları Haritası")
            map_window.geometry("800x600")  # Genişlik x Yükseklik
            map_window.transient(
                self.root
            )  # Bu pencerenin ana pencereye bağlı olduğunu belirttik
            map_window.grab_set()  # Bu pencerenin ön planda olduğunu belirttim
            map_window.update()

            # Harita oluştur
            m = folium.Map(
                location=[39.9334, 32.8597], zoom_start=6
            )  # Türkiye'nin ortası

            # Havaalanlarını haritaya ekledim
            for data in self.havalimanı_data["havaalanlari"]:
                if (
                    isinstance(data, dict)
                    and "Latitude" in data
                    and "Longitude" in data
                ):
                    try:
                        lat, lon = float(data["Latitude"]), float(data["Longitude"])
                        folium.Marker([lat, lon], popup=data.get("isim", "")).add_to(m)
                    except ValueError:
                        print(f"Hata: Geçersiz Latitude veya Longitude değeri: {data}")
                else:
                    print(f"Hata: {data} bir sözlük değil veya eksik alanlara sahip.")

            # Haritayı HTML dosyasına kaydet ve tarayıcıda aç
            m.save("airports_map.html")
            webbrowser.open("file://" + os.path.abspath("airports_map.html"))

            # Pencere içeriğini güncelle
            map_window.update_idletasks()
        else:
            messagebox.showinfo("Uyarı", "Lütfen önce havaalanı verilerini okuyun.")

    def get_weather(self):
        def kelvin_to_celsius(kelvin):
            return kelvin - 273.15

        if self.havalimanı_data and "havaalanlari" in self.havalimanı_data:
            # Kullanıcıdan havaalanı seçimini al
            selected_airport = simpledialog.askstring(
                "Havaalanı Seç",
                "Hava durumu bilgisini almak istediğiniz havaalanını girin:"
            )

            if selected_airport:
                # Seçilen havaalanını bul
                selected_havalimanı_data = next(
                    (
                        data
                        for data in self.havalimanı_data["havaalanlari"]
                        if data.get("isim") == selected_airport
                    ),
                    None,
                )

                if selected_havalimanı_data:
                    # OpenWeatherMap API'inden hava durumu verilerini al
                    api_key = "2d47652de88f53b6ed49df5b3727b486"  # OpenWeatherMap API anahtarını buraya ekleyin
                    url = f"http://api.openweathermap.org/data/2.5/weather?lat={selected_havalimanı_data['Latitude']}&lon={selected_havalimanı_data['Longitude']}&appid={api_key}"

                    try:
                        response = requests.get(url)
                        response.raise_for_status()
                        weather_data = response.json()

                        # Sıcaklık değerini Kelvin'den Celsius'a dönüştür
                        temperature_kelvin = weather_data["main"]["temp"]
                        temperature_celsius = kelvin_to_celsius(temperature_kelvin)

                        # Hava durumu verilerini göster
                        description = weather_data["weather"][0]["description"]
                        messagebox.showinfo(
                            "Hava Durumu",
                            f"{selected_airport} Hava Durumu: {description}\nSıcaklık: {temperature_celsius:.2f}°C",
                        )
                    except requests.exceptions.RequestException as e:
                        print(f"Hava durumu bilgisi alınamadı: {e}")
                        messagebox.showinfo("Hata", "Hava durumu bilgisi alınamadı.")
                else:
                    messagebox.showinfo("Uyarı", "Seçilen havaalanı verileri bulunamadı.")
        else:
            messagebox.showinfo("Uyarı", "Lütfen önce havaalanı verilerini okuyun.")


#! Uygulama penceresini oluştur
root = tk.Tk()
app = AirportApp(root)
app.set_theme()  # Temayı uyguladım
root.mainloop()