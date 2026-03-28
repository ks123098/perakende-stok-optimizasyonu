import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class RetailStockDataGenerator:
    def __init__(self):
        self.categories = [
            'Elektronik', 'Giyim', 'Ev & Yaşam', 'Spor & Outdoor', 
            'Kozmetik', 'Kitap & Hobi', 'Oyuncak', 'Gıda & İçecek'
        ]
        
        self.brands = {
            'Elektronik': ['Samsung', 'Apple', 'Xiaomi', 'Huawei', 'LG', 'Sony'],
            'Giyim': ['Nike', 'Adidas', 'Zara', 'H&M', 'Mavi', 'Koton'],
            'Ev & Yaşam': ['IKEA', 'Arçelik', 'Beko', 'Philips', 'Bosch', 'Vestel'],
            'Spor & Outdoor': ['Nike', 'Adidas', 'Puma', 'Under Armour', 'Columbia'],
            'Kozmetik': ['L\'Oreal', 'Nivea', 'Garnier', 'Maybelline', 'MAC'],
            'Kitap & Hobi': ['Penguin', 'Random House', 'Scholastic', 'HarperCollins'],
            'Oyuncak': ['LEGO', 'Hasbro', 'Mattel', 'Fisher-Price', 'Playmobil'],
            'Gıda & İçecek': ['Nestle', 'Coca-Cola', 'Pepsi', 'Unilever', 'Danone']
        }
        
        self.suppliers = [
            'ABC Tedarik Ltd.', 'XYZ Dağıtım A.Ş.', 'Modern Lojistik', 
            'Hızlı Tedarik', 'Güvenilir Dağıtım', 'Kalite Tedarik'
        ]
        
        self.locations = [
            'İstanbul Merkez', 'Ankara Şube', 'İzmir Şube', 'Bursa Şube',
            'Antalya Şube', 'Adana Şube', 'Konya Şube', 'Gaziantep Şube'
        ]

    def generate_products(self, num_products=500):
        """Ürün bilgilerini oluştur"""
        products = []
        
        for i in range(num_products):
            category = random.choice(self.categories)
            brand = random.choice(self.brands[category])
            
            # Kategori bazlı fiyat aralıkları
            price_ranges = {
                'Elektronik': (500, 15000),
                'Giyim': (50, 800),
                'Ev & Yaşam': (100, 3000),
                'Spor & Outdoor': (80, 1200),
                'Kozmetik': (20, 400),
                'Kitap & Hobi': (15, 200),
                'Oyuncak': (30, 600),
                'Gıda & İçecek': (5, 150)
            }
            
            min_price, max_price = price_ranges[category]
            price = round(random.uniform(min_price, max_price), 2)
            
            # Maliyet hesapla (fiyatın %60-80'i arası)
            cost = round(price * random.uniform(0.6, 0.8), 2)
            
            # Ürün adı oluştur
            product_names = {
                'Elektronik': ['Telefon', 'Laptop', 'Tablet', 'Kulaklık', 'Kamera', 'Televizyon'],
                'Giyim': ['T-Shirt', 'Pantolon', 'Elbise', 'Ceket', 'Spor Ayakkabı', 'Gömlek'],
                'Ev & Yaşam': ['Masa', 'Sandalye', 'Lamba', 'Halı', 'Yastık', 'Çarşaf'],
                'Spor & Outdoor': ['Koşu Ayakkabısı', 'Spor Çantası', 'Mat', 'Su Şişesi', 'Şort'],
                'Kozmetik': ['Şampuan', 'Krem', 'Ruj', 'Fondöten', 'Parfüm', 'Deodorant'],
                'Kitap & Hobi': ['Roman', 'Bilim Kitabı', 'Çizim Seti', 'Puzzle', 'Müzik Aleti'],
                'Oyuncak': ['Araba', 'Bebek', 'Puzzle', 'Oyun Seti', 'Top', 'Yapı Blokları'],
                'Gıda & İçecek': ['Su', 'Meyve Suyu', 'Çikolata', 'Bisküvi', 'Kuruyemiş', 'Kahve']
            }
            
            product_name = f"{brand} {random.choice(product_names[category])} {random.randint(1, 999)}"
            
            products.append({
                'product_id': f'PRD{i+1:04d}',
                'product_name': product_name,
                'category': category,
                'brand': brand,
                'price': price,
                'cost': cost,
                'supplier': random.choice(self.suppliers),
                'location': random.choice(self.locations),
                'min_stock_level': random.randint(5, 50),
                'max_stock_level': random.randint(100, 500),
                'lead_time_days': random.randint(1, 14),
                'shelf_life_days': random.randint(30, 365) if category == 'Gıda & İçecek' else 999
            })
        
        return pd.DataFrame(products)

    def generate_stock_movements(self, products_df, days=365):
        """Stok hareketlerini oluştur"""
        stock_movements = []
        start_date = datetime.now() - timedelta(days=days)
        
        for _, product in products_df.iterrows():
            current_stock = random.randint(product['min_stock_level'], product['max_stock_level'])
            
            for day in range(days):
                date = start_date + timedelta(days=day)
                
                # Günlük satış miktarı (mevsimsellik ve hafta sonu etkisi)
                base_sales = random.randint(1, 20)
                
                # Hafta sonu etkisi
                if date.weekday() >= 5:  # Cumartesi, Pazar
                    base_sales = int(base_sales * 1.5)
                
                # Mevsimsellik (yaz aylarında daha fazla satış)
                if date.month in [6, 7, 8]:  # Yaz
                    base_sales = int(base_sales * 1.3)
                elif date.month in [12, 1, 2]:  # Kış
                    base_sales = int(base_sales * 0.8)
                
                # Rastgele dalgalanma
                daily_sales = max(0, int(np.random.normal(base_sales, base_sales * 0.3)))
                
                # Stok girişi (tedarik zamanına göre)
                if day % product['lead_time_days'] == 0 and current_stock < product['min_stock_level']:
                    restock_amount = random.randint(50, 200)
                    current_stock += restock_amount
                    stock_movements.append({
                        'date': date,
                        'product_id': product['product_id'],
                        'movement_type': 'IN',
                        'quantity': restock_amount,
                        'current_stock': current_stock,
                        'unit_cost': product['price'] * 0.6  # Tedarik maliyeti
                    })
                
                # Satış
                if daily_sales > 0:
                    current_stock = max(0, current_stock - daily_sales)
                    stock_movements.append({
                        'date': date,
                        'product_id': product['product_id'],
                        'movement_type': 'OUT',
                        'quantity': daily_sales,
                        'current_stock': current_stock,
                        'unit_cost': product['price']
                    })
        
        return pd.DataFrame(stock_movements)

    def generate_sales_data(self, products_df, days=365):
        """Satış verilerini oluştur"""
        sales_data = []
        start_date = datetime.now() - timedelta(days=days)
        
        for _, product in products_df.iterrows():
            for day in range(days):
                date = start_date + timedelta(days=day)
                
                # Günlük satış miktarı
                base_sales = random.randint(0, 15)
                
                # Fiyat etkisi (daha ucuz ürünler daha çok satılır)
                price_factor = 1 - (product['price'] / 15000) * 0.5
                base_sales = int(base_sales * price_factor)
                
                # Hafta sonu etkisi
                if date.weekday() >= 5:
                    base_sales = int(base_sales * 1.4)
                
                # Mevsimsellik
                if product['category'] == 'Giyim':
                    if date.month in [3, 4, 5, 9, 10]:  # İlkbahar/Sonbahar
                        base_sales = int(base_sales * 1.2)
                elif product['category'] == 'Spor & Outdoor':
                    if date.month in [6, 7, 8]:  # Yaz
                        base_sales = int(base_sales * 1.5)
                
                daily_sales = max(0, int(np.random.normal(base_sales, base_sales * 0.4)))
                
                if daily_sales > 0:
                    # İndirim olasılığı
                    discount = 0
                    if random.random() < 0.1:  # %10 olasılıkla indirim
                        discount = random.uniform(0.1, 0.3)
                    
                    final_price = product['price'] * (1 - discount)
                    revenue = daily_sales * final_price
                    
                    sales_data.append({
                        'date': date,
                        'product_id': product['product_id'],
                        'quantity_sold': daily_sales,
                        'unit_price': final_price,
                        'total_revenue': revenue,
                        'discount_rate': discount,
                        'location': product['location']
                    })
        
        return pd.DataFrame(sales_data)

    def generate_supplier_data(self, products_df):
        """Tedarikçi performans verilerini oluştur"""
        supplier_data = []
        
        for supplier in self.suppliers:
            supplier_products = products_df[products_df['supplier'] == supplier]
            
            for _, product in supplier_products.iterrows():
                # Tedarikçi performans metrikleri
                on_time_delivery_rate = random.uniform(0.85, 0.98)
                quality_score = random.uniform(0.90, 0.99)
                cost_variance = random.uniform(-0.05, 0.05)  # %5 sapma
                
                supplier_data.append({
                    'supplier_name': supplier,
                    'product_id': product['product_id'],
                    'on_time_delivery_rate': on_time_delivery_rate,
                    'quality_score': quality_score,
                    'cost_variance': cost_variance,
                    'lead_time_variance': random.uniform(-2, 2),  # gün cinsinden sapma
                    'payment_terms_days': random.choice([30, 45, 60, 90])
                })
        
        return pd.DataFrame(supplier_data)

    def generate_all_datasets(self):
        """Tüm veri setlerini oluştur"""
        print("🔄 Gerçekçi perakende stok veri setleri oluşturuluyor...")
        
        # Ürün verileri
        print("📦 Ürün verileri oluşturuluyor...")
        products_df = self.generate_products(500)
        
        # Stok hareketleri
        print("📊 Stok hareketleri oluşturuluyor...")
        stock_movements_df = self.generate_stock_movements(products_df, 365)
        
        # Satış verileri
        print("💰 Satış verileri oluşturuluyor...")
        sales_df = self.generate_sales_data(products_df, 365)
        
        # Tedarikçi verileri
        print("🏭 Tedarikçi verileri oluşturuluyor...")
        supplier_df = self.generate_supplier_data(products_df)
        
        # Veri setlerini kaydet
        print("💾 Veri setleri kaydediliyor...")
        products_df.to_csv('datasets/products.csv', index=False, encoding='utf-8-sig')
        stock_movements_df.to_csv('datasets/stock_movements.csv', index=False, encoding='utf-8-sig')
        sales_df.to_csv('datasets/sales.csv', index=False, encoding='utf-8-sig')
        supplier_df.to_csv('datasets/suppliers.csv', index=False, encoding='utf-8-sig')
        
        # Özet istatistikler
        print("\n📈 Veri Seti Özeti:")
        print(f"📦 Toplam Ürün Sayısı: {len(products_df)}")
        print(f"📊 Toplam Stok Hareketi: {len(stock_movements_df)}")
        print(f"💰 Toplam Satış Kaydı: {len(sales_df)}")
        print(f"🏭 Tedarikçi Performans Kaydı: {len(supplier_df)}")
        print(f"📅 Veri Aralığı: {stock_movements_df['date'].min()} - {stock_movements_df['date'].max()}")
        
        return products_df, stock_movements_df, sales_df, supplier_df

if __name__ == "__main__":
    # Veri seti oluşturucuyu başlat
    generator = RetailStockDataGenerator()
    
    # Tüm veri setlerini oluştur
    products, stock_movements, sales, suppliers = generator.generate_all_datasets()
    
    print("\n✅ Tüm veri setleri başarıyla oluşturuldu!")
    print("📁 'datasets' klasöründe şu dosyalar oluşturuldu:")
    print("   - products.csv (Ürün bilgileri)")
    print("   - stock_movements.csv (Stok hareketleri)")
    print("   - sales.csv (Satış verileri)")
    print("   - suppliers.csv (Tedarikçi performans)") 