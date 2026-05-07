from PIL import Image


def text_to_bits(text: str):
    """Ubah teks menjadi deretan bit (list 0/1) dengan prefix panjang data 32 bit."""
    data = text.encode('utf-8')
    length = len(data)

    # 32 bit untuk menyimpan panjang data (dalam byte)
    length_bits = [(length >> i) & 1 for i in range(31, -1, -1)]

    # bit-bit dari data
    data_bits = []
    for byte in data:
        for i in range(7, -1, -1):
            data_bits.append((byte >> i) & 1)

    return length_bits + data_bits


def bits_to_text(bits):
    """Ubah deretan bit menjadi teks, dengan asumsi 32 bit pertama = panjang data."""
    if len(bits) < 32:
        raise ValueError("Data di gambar terlalu pendek atau tidak valid.")

    # Ambil 32 bit pertama sebagai panjang (dalam byte)
    length_bits = bits[:32]
    length = 0
    for bit in length_bits:
        length = (length << 1) | bit

    total_data_bits = length * 8
    if len(bits) < 32 + total_data_bits:
        raise ValueError("Data di gambar tidak lengkap atau rusak.")

    data_bits = bits[32:32 + total_data_bits]

    # Kumpulkan tiap 8 bit menjadi 1 byte
    data_bytes = bytearray()
    for i in range(0, len(data_bits), 8):
        byte = 0
        for bit in data_bits[i:i+8]:
            byte = (byte << 1) | bit
        data_bytes.append(byte)

    return data_bytes.decode('utf-8', errors='replace')


def encode_image(input_path, output_path, message):
    """Sembunyikan pesan ke dalam gambar."""
    img = Image.open(input_path).convert('RGB')
    width, height = img.size
    pixels = img.load()

    bits = text_to_bits(message)
    capacity = width * height * 3  # 3 channel (R,G,B), 1 bit per channel

    if len(bits) > capacity:
        raise ValueError(
            f"Pesan terlalu panjang. Kapasitas bit: {capacity}, "
            f"dibutuhkan: {len(bits)}"
        )

    bit_index = 0
    for y in range(height):
        for x in range(width):
            if bit_index >= len(bits):
                break

            r, g, b = pixels[x, y]

            # Ubah LSB masing-masing channel jika masih ada bit yang harus ditulis
            if bit_index < len(bits):
                r = (r & ~1) | bits[bit_index]
                bit_index += 1
            if bit_index < len(bits):
                g = (g & ~1) | bits[bit_index]
                bit_index += 1
            if bit_index < len(bits):
                b = (b & ~1) | bits[bit_index]
                bit_index += 1

            pixels[x, y] = (r, g, b)

        if bit_index >= len(bits):
            break

    # Simpan sebagai PNG supaya tidak dikompresi lossy
    img.save(output_path, format='PNG')


def decode_image(input_path):
    """Baca pesan tersembunyi dari gambar."""
    img = Image.open(input_path).convert('RGB')
    width, height = img.size
    pixels = img.load()

    bits = []
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            bits.append(r & 1)
            bits.append(g & 1)
            bits.append(b & 1)

    # Ubah bit-bit menjadi teks
    message = bits_to_text(bits)
    return message


def main():
    print("=== Program Steganografi Gambar (Python) ===")
    print("1. Sembunyikan / buat pesan rahasia")
    print("2. Baca / lihat pesan rahasia")
    choice = input("Pilih menu (1/2): ").strip()

    if choice == '1':
        source = input("Nama file gambar sumber (contoh: input.png): ").strip()
        target = input("Nama file gambar output (contoh: output.png): ").strip()
        message = input("Tulis pesan rahasia yang akan disembunyikan: ")

        try:
            encode_image(source, target, message)
            print(f"Pesan berhasil disembunyikan ke dalam file: {target}")
        except Exception as e:
            print("Terjadi kesalahan saat menyembunyikan pesan:", e)

    elif choice == '2':
        source = input("Nama file gambar yang berisi pesan (contoh: output.png): ").strip()
        try:
            message = decode_image(source)
            print("\n=== Pesan Rahasia Ditemukan ===")
            print(message)
        except Exception as e:
            print("Terjadi kesalahan saat membaca pesan:", e)
    else:
        print("Pilihan tidak dikenal. Jalankan ulang program dan pilih 1 atau 2.")


if __name__ == "__main__":
    main()