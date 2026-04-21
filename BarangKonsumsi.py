from datetime import datetime
import json
import os

# --- 1. KELAS INDUK ---
class Barang:
    def __init__(self, id_barang, nama, harga):
        self.id_barang = id_barang
        self.nama = nama
        self.harga = harga

    def info(self):
        return f"[{self.id_barang}] {self.nama:18} | Rp{self.harga:10,}"

    def to_dict(self):
        return {"tipe": "umum", "id": self.id_barang, "nama": self.nama, "harga": self.harga}

# --- 2. KELAS ANAK (ELEKTRONIK) ---
class BarangElektronik(Barang):
    def __init__(self, id_barang, nama, harga, garansi):
        super().__init__(id_barang, nama, harga)
        self.garansi = garansi

    def info(self):
        return f"{super().info()} | Garansi: {self.garansi} bln"

    def to_dict(self):
        d = super().to_dict()
        d.update({"tipe": "elektronik", "garansi": self.garansi})
        return d

# --- 3. KELAS ANAK (KONSUMSI) + VALIDASI KADALUARSA ---
class BarangKonsumsi(Barang):
    def __init__(self, id_barang, nama, harga, tgl_exp):
        super().__init__(id_barang, nama, harga)
        self.tgl_exp = tgl_exp

    def info(self):
        # Logika pengecekan tanggal
        sekarang = datetime.now()
        tgl_kadaluarsa = datetime.strptime(self.tgl_exp, "%Y-%m-%d")

        status = "AMAN"
        if sekarang > tgl_kadaluarsa:
            status = "!!! KADALUARSA !!!"

        return f"{super().info()} | Exp: {self.tgl_exp} | Status: {status}"

    def to_dict(self):
        d = super().to_dict()
        d.update({"tipe": "konsumsi", "tgl_exp": self.tgl_exp})
        return d

# --- 4. KELAS MANAGER (GUDANG) ---
class GudangPolimorfik:
    def __init__(self, file_db='gudang_v3.json'):
        self.file_db = file_db
        self.koleksi = []
        self.muat_data()

    def tambah_barang(self, objek_barang):
        self.koleksi.append(objek_barang)
        self.simpan_data()

    def simpan_data(self):
        with open(self.file_db, 'w') as f:
            data = [b.to_dict() for b in self.koleksi]
            json.dump(data, f, indent=4)

    def muat_data(self):
        if os.path.exists(self.file_db):
            with open(self.file_db, 'r') as f:
                content = f.read()
                if content:
                    data_list = json.loads(content)
                    self.koleksi = []
                    for d in data_list:
                        if d['tipe'] == "elektronik":
                            obj = BarangElektronik(d['id'], d['nama'], d['harga'], d['garansi'])
                        elif d['tipe'] == "konsumsi":
                            obj = BarangKonsumsi(d['id'], d['nama'], d['harga'], d['tgl_exp'])
                        else:
                            obj = Barang(d['id'], d['nama'], d['harga'])
                        self.koleksi.append(obj)

    def laporan_stok(self):
        print("\n" + "="*75)
        print(f"{'ID':6} | {'NAMA BARANG':18} | {'HARGA':13} | {'KETERANGAN TAMBAHAN'}")
        print("-" * 75)
        for b in self.koleksi:
            print(b.info()) # POLIMORFISME BERAKSI DI SINI!
        print("="*75)

# --- 5. MAIN PROGRAM ---
def main():
    app = GudangPolimorfik()

    if not app.koleksi:
        # Menambah data contoh jika database kosong
        app.tambah_barang(BarangElektronik("E01", "Laptop Pro", 12000000, 12))
        app.tambah_barang(BarangKonsumsi("K02", "Roti Coklat", 15000, "2024-05-10")) # Pasti kadaluarsa di 2026
        app.tambah_barang(BarangKonsumsi("K03", "Susu Segar", 20000, "2026-12-31")) # Masih aman

    app.laporan_stok()

if __name__ == "__main__":
    main()