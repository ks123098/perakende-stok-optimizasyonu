# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Türkçe karakter desteği için
plt.rcParams['font.family'] = ['DejaVu Sans']

class StockOptimizationAnalyzer:
    def __init__(self):
        self.products = None
        self.stock_movements = None
        self.sales = None
        self.suppliers = None
        
    def load_data(self):
        """Veri setlerini yükle"""
        print("📊 Veri setleri yükleniyor...")
        
        self.products = pd.read_csv('datasets/products.csv')
        self.stock_movements = pd.read_csv('datasets/stock_movements.csv')
        self.sales = pd.read_csv('datasets/sales.csv')
        self.suppliers = pd.read_csv('datasets/suppliers.csv')
        
        # Tarih sütunlarını datetime'a çevir
        self.stock_movements['date'] = pd.to_datetime(self.stock_movements['date'])
        self.sales['date'] = pd.to_datetime(self.sales['date'])
        
        print(f"✅ {len(self.products)} ürün, {len(self.stock_movements)} stok hareketi, {len(self.sales)} satış kaydı yüklendi")
    
    def abc_analysis(self):
        """ABC Analizi - Ürünleri değer bazında kategorize et"""
        print("\n🔍 ABC Analizi yapılıyor...")
        
        # Ürün bazında toplam satış değeri hesapla
        product_value = self.sales.groupby('product_id').agg({
            'total_revenue': 'sum',
            'quantity_sold': 'sum'
        }).reset_index()
        
        # Ürün bilgileriyle birleştir
        product_analysis = product_value.merge(self.products[['product_id', 'product_name', 'category', 'price']], on='product_id')
        
        # Toplam değeri hesapla
        total_value = product_analysis['total_revenue'].sum()
        
        # Yüzdelik değerleri hesapla
        product_analysis['value_percentage'] = (product_analysis['total_revenue'] / total_value) * 100
        product_analysis['cumulative_percentage'] = product_analysis['value_percentage'].cumsum()
        
        # ABC kategorilerini belirle
        def categorize_abc(cumulative):
            if cumulative <= 80:
                return 'A'
            elif cumulative <= 95:
                return 'B'
            else:
                return 'C'
        
        product_analysis['abc_category'] = product_analysis['cumulative_percentage'].apply(categorize_abc)
        
        # Sonuçları göster
        print("\n📈 ABC Analizi Sonuçları:")
        abc_summary = product_analysis.groupby('abc_category').agg({
            'product_id': 'count',
            'total_revenue': 'sum',
            'value_percentage': 'sum'
        }).round(2)
        
        abc_summary.columns = ['Ürün Sayısı', 'Toplam Gelir', 'Değer Yüzdesi']
        print(abc_summary)
        
        # Kategori bazında ABC dağılımı
        print("\n🏷️ Kategori Bazında ABC Dağılımı:")
        category_abc = pd.crosstab(product_analysis['category'], product_analysis['abc_category'])
        print(category_abc)
        
        return product_analysis
    
    def eoq_analysis(self):
        """EOQ (Economic Order Quantity) Analizi"""
        print("\n📦 EOQ Analizi yapılıyor...")
        
        # Ürün bazında yıllık talep hesapla
        annual_demand = self.sales.groupby('product_id').agg({
            'quantity_sold': 'sum'
        }).reset_index()
        annual_demand.columns = ['product_id', 'annual_demand']
        
        # Ürün bilgileriyle birleştir
        eoq_data = annual_demand.merge(self.products[['product_id', 'product_name', 'price', 'lead_time_days']], on='product_id')
        
        # EOQ parametreleri (varsayılan değerler)
        ordering_cost = 50  # Sipariş maliyeti
        holding_cost_rate = 0.20  # Stok tutma maliyeti oranı (%20)
        
        # EOQ hesapla
        eoq_data['holding_cost_per_unit'] = eoq_data['price'] * holding_cost_rate
        eoq_data['eoq'] = np.sqrt((2 * eoq_data['annual_demand'] * ordering_cost) / eoq_data['holding_cost_per_unit'])
        eoq_data['eoq'] = eoq_data['eoq'].round(0).astype(int)
        
        # Yıllık sipariş sayısı
        eoq_data['orders_per_year'] = (eoq_data['annual_demand'] / eoq_data['eoq']).round(2)
        
        # Toplam maliyet
        eoq_data['total_ordering_cost'] = eoq_data['orders_per_year'] * ordering_cost
        eoq_data['total_holding_cost'] = (eoq_data['eoq'] / 2) * eoq_data['holding_cost_per_unit']
        eoq_data['total_cost'] = eoq_data['total_ordering_cost'] + eoq_data['total_holding_cost']
        
        # Reorder point (sipariş noktası)
        eoq_data['daily_demand'] = eoq_data['annual_demand'] / 365
        eoq_data['reorder_point'] = (eoq_data['daily_demand'] * eoq_data['lead_time_days']).round(0).astype(int)
        
        print(f"\n📊 EOQ Analizi Özeti:")
        print(f"Ortalama EOQ: {eoq_data['eoq'].mean():.0f} adet")
        print(f"Ortalama Yıllık Sipariş Sayısı: {eoq_data['orders_per_year'].mean():.1f}")
        print(f"Toplam Stok Maliyeti: {eoq_data['total_cost'].sum():,.0f} TL")
        
        # En yüksek EOQ'lu ürünler
        print(f"\n🔝 En Yüksek EOQ'lu 10 Ürün:")
        top_eoq = eoq_data.nlargest(10, 'eoq')[['product_name', 'annual_demand', 'eoq', 'reorder_point']]
        print(top_eoq.to_string(index=False))
        
        return eoq_data
    
    def seasonality_trend_analysis(self):
        """Mevsimsellik ve Trend Analizi"""
        print("\n📅 Mevsimsellik ve Trend Analizi yapılıyor...")

        # Satış verisi ile ürün verisini birleştir (kategori bilgisi için)
        sales_with_category = self.sales.merge(
            self.products[['product_id', 'category']], 
            on='product_id', 
            how='left'
        )

        # Aylık satış verilerini hesapla
        monthly_sales = sales_with_category.copy()
        monthly_sales['year'] = monthly_sales['date'].dt.year
        monthly_sales['month'] = monthly_sales['date'].dt.month
        monthly_sales = monthly_sales.groupby(['year', 'month']).agg({
            'quantity_sold': 'sum',
            'total_revenue': 'sum'
        }).reset_index()

        # Mevsimsellik analizi
        monthly_avg = monthly_sales.groupby('month').agg({
            'quantity_sold': 'mean',
            'total_revenue': 'mean'
        }).round(2)

        print(f"\n🌤️ Aylık Ortalama Satış Performansı:")
        print(monthly_avg)

        # En iyi ve en kötü aylar
        best_month = monthly_avg['total_revenue'].idxmax()
        worst_month = monthly_avg['total_revenue'].idxmin()

        print(f"\n🏆 En İyi Ay: {best_month}. ay ({monthly_avg.loc[best_month, 'total_revenue']:,.0f} TL)")
        print(f"📉 En Kötü Ay: {worst_month}. ay ({monthly_avg.loc[worst_month, 'total_revenue']:,.0f} TL)")

        # Kategori bazında mevsimsellik
        category_monthly = sales_with_category.copy()
        category_monthly['month'] = category_monthly['date'].dt.month
        category_monthly = category_monthly.groupby(['category', 'month'])['total_revenue'].sum().reset_index()

        print(f"\n🏷️ Kategori Bazında Mevsimsellik:")
        for category in category_monthly['category'].unique():
            cat_data = category_monthly[category_monthly['category'] == category]
            best_month_cat = cat_data.loc[cat_data['total_revenue'].idxmax(), 'month']
            print(f"{category}: En iyi ay {best_month_cat}. ay")

        return monthly_sales, category_monthly
    
    def supplier_performance_analysis(self):
        """Tedarikçi Performans Analizi"""
        print("\n🏭 Tedarikçi Performans Analizi yapılıyor...")
        
        # Tedarikçi bazında performans özeti
        supplier_performance = self.suppliers.groupby('supplier_name').agg({
            'on_time_delivery_rate': 'mean',
            'quality_score': 'mean',
            'cost_variance': 'mean',
            'lead_time_variance': 'mean',
            'payment_terms_days': 'mean'
        }).round(4)
        
        supplier_performance.columns = [
            'Ortalama Teslimat Oranı',
            'Ortalama Kalite Skoru',
            'Ortalama Maliyet Sapması',
            'Ortalama Teslimat Sapması',
            'Ortalama Ödeme Vadesi'
        ]
        
        print(f"\n📊 Tedarikçi Performans Özeti:")
        print(supplier_performance)
        
        # En iyi ve en kötü tedarikçiler
        best_delivery = supplier_performance['Ortalama Teslimat Oranı'].idxmax()
        best_quality = supplier_performance['Ortalama Kalite Skoru'].idxmax()
        worst_cost = supplier_performance['Ortalama Maliyet Sapması'].idxmin()
        
        print(f"\n🏆 En İyi Teslimat: {best_delivery}")
        print(f"🏆 En İyi Kalite: {best_quality}")
        print(f"💰 En Düşük Maliyet Sapması: {worst_cost}")
        
        # Risk skoru hesapla
        supplier_performance['risk_score'] = (
            (1 - supplier_performance['Ortalama Teslimat Oranı']) * 0.4 +
            (1 - supplier_performance['Ortalama Kalite Skoru']) * 0.3 +
            abs(supplier_performance['Ortalama Maliyet Sapması']) * 0.3
        )
        
        print(f"\n⚠️ Tedarikçi Risk Skorları:")
        risk_scores = supplier_performance['risk_score'].sort_values()
        for supplier, risk in risk_scores.items():
            risk_level = "Düşük" if risk < 0.1 else "Orta" if risk < 0.2 else "Yüksek"
            print(f"{supplier}: {risk:.4f} ({risk_level})")
        
        return supplier_performance
    
    def stock_level_optimization(self):
        """Stok Seviyesi Optimizasyonu"""
        print("\n⚖️ Stok Seviyesi Optimizasyonu yapılıyor...")
        
        # Güncel stok seviyelerini al
        latest_stock = self.stock_movements.groupby('product_id')['current_stock'].last().reset_index()
        
        # Ürün bilgileriyle birleştir
        stock_analysis = latest_stock.merge(self.products[['product_id', 'product_name', 'min_stock_level', 'max_stock_level']], on='product_id')
        
        # Stok durumu analizi
        stock_analysis['stock_status'] = np.where(
            stock_analysis['current_stock'] <= stock_analysis['min_stock_level'],
            'Kritik Seviye',
            np.where(
                stock_analysis['current_stock'] >= stock_analysis['max_stock_level'],
                'Aşırı Stok',
                'Normal'
            )
        )
        
        # Stok durumu özeti
        status_summary = stock_analysis['stock_status'].value_counts()
        print(f"\n📊 Güncel Stok Durumu:")
        print(status_summary)
        
        # Kritik seviyedeki ürünler
        critical_stock = stock_analysis[stock_analysis['stock_status'] == 'Kritik Seviye']
        if len(critical_stock) > 0:
            print(f"\n🚨 Kritik Seviyedeki Ürünler ({len(critical_stock)} adet):")
            critical_display = critical_stock[['product_name', 'current_stock', 'min_stock_level']].head(10)
            print(critical_display.to_string(index=False))
        
        # Aşırı stoktaki ürünler
        excess_stock = stock_analysis[stock_analysis['stock_status'] == 'Aşırı Stok']
        if len(excess_stock) > 0:
            print(f"\n📦 Aşırı Stoktaki Ürünler ({len(excess_stock)} adet):")
            excess_display = excess_stock[['product_name', 'current_stock', 'max_stock_level']].head(10)
            print(excess_display.to_string(index=False))
        
        return stock_analysis
    
    def stock_turnover_analysis(self):
        """Stok Devir Hızı Analizi"""
        print("\n🔄 Stok Devir Hızı Analizi yapılıyor...")
        
        # Satış verisi ile ürün verisini birleştir
        sales_with_products = self.sales.merge(
            self.products[['product_id', 'product_name', 'category', 'price']], 
            on='product_id', 
            how='left'
        )
        
        # Ürün bazında stok devir hızı hesapla
        turnover_analysis = sales_with_products.groupby(['product_id', 'product_name', 'category']).agg({
            'quantity_sold': 'sum',
            'total_revenue': 'sum'
        }).reset_index()
        
        # Ortalama stok seviyesi (son 30 günlük)
        latest_date = self.stock_movements['date'].max()
        thirty_days_ago = latest_date - timedelta(days=30)
        
        avg_stock = self.stock_movements[
            self.stock_movements['date'] >= thirty_days_ago
        ].groupby('product_id')['current_stock'].mean().reset_index()
        
        # Stok devir hızı hesapla (yıllık satış / ortalama stok)
        turnover_analysis = turnover_analysis.merge(avg_stock, on='product_id', how='left')
        turnover_analysis['stock_turnover'] = (turnover_analysis['quantity_sold'] / turnover_analysis['current_stock']).round(2)
        turnover_analysis['days_to_sell'] = (365 / turnover_analysis['stock_turnover']).round(0)
        
        # Devir hızı kategorileri
        def categorize_turnover(turnover):
            if turnover >= 12:  # Ayda 1 kez veya daha sık
                return 'Yüksek'
            elif turnover >= 6:  # 2 ayda 1 kez
                return 'Orta'
            elif turnover >= 2:  # 6 ayda 1 kez
                return 'Düşük'
            else:
                return 'Çok Düşük'
        
        turnover_analysis['turnover_category'] = turnover_analysis['stock_turnover'].apply(categorize_turnover)
        
        print(f"\n📊 Stok Devir Hızı Özeti:")
        turnover_summary = turnover_analysis.groupby('turnover_category').agg({
            'product_id': 'count',
            'stock_turnover': 'mean',
            'total_revenue': 'sum'
        }).round(2)
        
        turnover_summary.columns = ['Ürün Sayısı', 'Ortalama Devir Hızı', 'Toplam Gelir']
        print(turnover_summary)
        
        # En hızlı ve en yavaş satılan ürünler
        print(f"\n🚀 En Hızlı Satılan 10 Ürün:")
        fast_sellers = turnover_analysis.nlargest(10, 'stock_turnover')[['product_name', 'category', 'stock_turnover', 'days_to_sell']]
        print(fast_sellers.to_string(index=False))
        
        print(f"\n🐌 En Yavaş Satılan 10 Ürün:")
        slow_sellers = turnover_analysis.nsmallest(10, 'stock_turnover')[['product_name', 'category', 'stock_turnover', 'days_to_sell']]
        print(slow_sellers.to_string(index=False))
        
        return turnover_analysis
    
    def demand_forecasting(self):
        """Talep Tahmini Analizi"""
        print("\n🔮 Talep Tahmini Analizi yapılıyor...")
        
        # Aylık satış trendlerini hesapla
        monthly_demand = self.sales.copy()
        monthly_demand['year_month'] = monthly_demand['date'].dt.to_period('M')
        
        monthly_trends = monthly_demand.groupby(['product_id', 'year_month']).agg({
            'quantity_sold': 'sum'
        }).reset_index()
        
        # Basit trend analizi (son 3 ay ortalaması)
        latest_month = monthly_trends['year_month'].max()
        three_months_ago = latest_month - 3
        
        recent_demand = monthly_trends[
            monthly_trends['year_month'] >= three_months_ago
        ].groupby('product_id')['quantity_sold'].mean().reset_index()
        
        # Ürün bilgileriyle birleştir
        demand_forecast = recent_demand.merge(
            self.products[['product_id', 'product_name', 'category']], 
            on='product_id', 
            how='left'
        )
        
        # Gelecek ay tahmini (basit projeksiyon)
        demand_forecast['next_month_forecast'] = (demand_forecast['quantity_sold'] * 1.05).round(0)  # %5 büyüme varsayımı
        
        # Talep kategorileri
        def categorize_demand(forecast):
            if forecast >= 100:
                return 'Yüksek Talep'
            elif forecast >= 50:
                return 'Orta Talep'
            elif forecast >= 20:
                return 'Düşük Talep'
            else:
                return 'Çok Düşük Talep'
        
        demand_forecast['demand_category'] = demand_forecast['next_month_forecast'].apply(categorize_demand)
        
        print(f"\n📈 Talep Tahmini Özeti:")
        demand_summary = demand_forecast.groupby('demand_category').agg({
            'product_id': 'count',
            'next_month_forecast': 'sum'
        }).round(0)
        
        demand_summary.columns = ['Ürün Sayısı', 'Toplam Tahmini Talep']
        print(demand_summary)
        
        # En yüksek talep tahmini olan ürünler
        print(f"\n🔥 En Yüksek Talep Tahmini (Gelecek Ay):")
        high_demand = demand_forecast.nlargest(10, 'next_month_forecast')[['product_name', 'category', 'next_month_forecast']]
        print(high_demand.to_string(index=False))
        
        return demand_forecast
    
    def branch_analysis(self):
        """Şube Bazlı Analiz"""
        print("\n🏢 Şube Bazlı Analiz yapılıyor...")
        
        # Satış verisinde şube bilgisi varsa kullan, yoksa simüle et
        if 'branch_id' not in self.sales.columns:
            # Şube bilgisi yoksa simüle et
            np.random.seed(42)
            self.sales['branch_id'] = np.random.choice(['Şube A', 'Şube B', 'Şube C', 'Şube D'], size=len(self.sales))
        
        # Şube bazında satış performansı
        branch_performance = self.sales.groupby('branch_id').agg({
            'quantity_sold': 'sum',
            'total_revenue': 'sum',
            'product_id': 'nunique'
        }).reset_index()
        
        branch_performance.columns = ['Şube', 'Toplam Satış Miktarı', 'Toplam Gelir', 'Ürün Çeşidi']
        branch_performance['Ortalama Satış/Ürün'] = (branch_performance['Toplam Satış Miktarı'] / branch_performance['Ürün Çeşidi']).round(0)
        
        print(f"\n📊 Şube Performans Özeti:")
        print(branch_performance.to_string(index=False))
        
        # En iyi ve en kötü performans gösteren şubeler
        best_branch = branch_performance.loc[branch_performance['Toplam Gelir'].idxmax(), 'Şube']
        worst_branch = branch_performance.loc[branch_performance['Toplam Gelir'].idxmin(), 'Şube']
        
        print(f"\n🏆 En İyi Performans: {best_branch}")
        print(f"📉 En Düşük Performans: {worst_branch}")
        
        # Şube bazında kategori analizi
        branch_category = self.sales.groupby(['branch_id', 'product_id']).agg({
            'quantity_sold': 'sum'
        }).reset_index()
        
        branch_category = branch_category.merge(
            self.products[['product_id', 'category']], 
            on='product_id', 
            how='left'
        )
        
        branch_category_summary = branch_category.groupby(['branch_id', 'category'])['quantity_sold'].sum().reset_index()
        
        print(f"\n🏷️ Şube Bazında Kategori Performansı:")
        for branch in branch_category_summary['branch_id'].unique():
            branch_data = branch_category_summary[branch_category_summary['branch_id'] == branch]
            best_category = branch_data.loc[branch_data['quantity_sold'].idxmax(), 'category']
            print(f"{branch}: En iyi kategori {best_category}")
        
        return branch_performance, branch_category_summary
    
    def product_profitability_analysis(self):
        """Ürün Karlılığı Analizi"""
        print("\n💰 Ürün Karlılığı Analizi yapılıyor...")
        
        # Satış verisi ile ürün verisini birleştir
        sales_with_products = self.sales.merge(
            self.products[['product_id', 'product_name', 'category', 'price', 'cost']], 
            on='product_id', 
            how='left'
        )
        
        # Karlılık hesaplamaları
        profitability = sales_with_products.groupby(['product_id', 'product_name', 'category']).agg({
            'quantity_sold': 'sum',
            'total_revenue': 'sum',
            'price': 'first',
            'cost': 'first'
        }).reset_index()
        
        # Karlılık metrikleri
        profitability['total_cost'] = profitability['quantity_sold'] * profitability['cost']
        profitability['gross_profit'] = profitability['total_revenue'] - profitability['total_cost']
        profitability['profit_margin'] = (profitability['gross_profit'] / profitability['total_revenue'] * 100).round(2)
        profitability['profit_per_unit'] = (profitability['gross_profit'] / profitability['quantity_sold']).round(2)
        
        # Karlılık kategorileri
        def categorize_profitability(margin):
            if margin >= 30:
                return 'Yüksek Karlılık'
            elif margin >= 15:
                return 'Orta Karlılık'
            elif margin >= 5:
                return 'Düşük Karlılık'
            else:
                return 'Zarar'
        
        profitability['profitability_category'] = profitability['profit_margin'].apply(categorize_profitability)
        
        print(f"\n📊 Karlılık Analizi Özeti:")
        profit_summary = profitability.groupby('profitability_category').agg({
            'product_id': 'count',
            'gross_profit': 'sum',
            'profit_margin': 'mean'
        }).round(2)
        
        profit_summary.columns = ['Ürün Sayısı', 'Toplam Kar', 'Ortalama Kar Marjı']
        print(profit_summary)
        
        # En karlı ve en az karlı ürünler
        print(f"\n💎 En Karlı 10 Ürün:")
        most_profitable = profitability.nlargest(10, 'profit_margin')[['product_name', 'category', 'profit_margin', 'gross_profit']]
        print(most_profitable.to_string(index=False))
        
        print(f"\n📉 En Az Karlı 10 Ürün:")
        least_profitable = profitability.nsmallest(10, 'profit_margin')[['product_name', 'category', 'profit_margin', 'gross_profit']]
        print(least_profitable.to_string(index=False))
        
        return profitability
    
    def stockout_analysis(self):
        """Stoksuzluk Analizi"""
        print("\n🚫 Stoksuzluk Analizi yapılıyor...")
        
        # Stok hareketlerinde stoksuzluk durumları
        stockout_events = self.stock_movements[self.stock_movements['current_stock'] == 0].copy()
        
        if len(stockout_events) > 0:
            # Stoksuzluk analizi
            stockout_analysis = stockout_events.groupby('product_id').agg({
                'date': 'count',
                'current_stock': 'min'
            }).reset_index()
            
            stockout_analysis.columns = ['product_id', 'stokout_count', 'min_stock']
            
            # Ürün bilgileriyle birleştir
            stockout_analysis = stockout_analysis.merge(
                self.products[['product_id', 'product_name', 'category']], 
                on='product_id', 
                how='left'
            )
            
            # Stoksuzluk risk kategorileri
            def categorize_stockout_risk(count):
                if count >= 10:
                    return 'Yüksek Risk'
                elif count >= 5:
                    return 'Orta Risk'
                elif count >= 2:
                    return 'Düşük Risk'
                else:
                    return 'Minimal Risk'
            
            stockout_analysis['stockout_risk'] = stockout_analysis['stokout_count'].apply(categorize_stockout_risk)
            
            print(f"\n📊 Stoksuzluk Analizi Özeti:")
            stockout_summary = stockout_analysis.groupby('stockout_risk').agg({
                'product_id': 'count'
            })
            
            stockout_summary.columns = ['Ürün Sayısı']
            print(stockout_summary)
            
            # En çok stoksuzluk yaşanan ürünler
            print(f"\n🚨 En Çok Stoksuzluk Yaşanan 10 Ürün:")
            frequent_stockouts = stockout_analysis.nlargest(10, 'stokout_count')[['product_name', 'category', 'stokout_count']]
            print(frequent_stockouts.to_string(index=False))
            
        else:
            print(f"\n✅ Hiç stoksuzluk kaydı bulunamadı!")
            stockout_analysis = pd.DataFrame()
        
        # Potansiyel stoksuzluk riski (kritik seviyedeki ürünler)
        critical_stock = self.stock_movements.groupby('product_id')['current_stock'].last().reset_index()
        critical_stock = critical_stock.merge(
            self.products[['product_id', 'product_name', 'category', 'min_stock_level']], 
            on='product_id', 
            how='left'
        )
        
        critical_stock['stockout_risk_score'] = (critical_stock['min_stock_level'] - critical_stock['current_stock']) / critical_stock['min_stock_level']
        critical_stock['stockout_risk_score'] = critical_stock['stockout_risk_score'].clip(lower=0)
        
        high_risk_products = critical_stock[critical_stock['stockout_risk_score'] > 0.5]
        
        if len(high_risk_products) > 0:
            print(f"\n⚠️ Yüksek Stoksuzluk Riski Olan Ürünler:")
            risk_display = high_risk_products.nlargest(10, 'stockout_risk_score')[['product_name', 'category', 'current_stock', 'min_stock_level']]
            print(risk_display.to_string(index=False))
        
        return stockout_analysis, critical_stock
    
    def basket_analysis(self):
        """Müşteri Sepet Analizi"""
        print("\n🛒 Müşteri Sepet Analizi yapılıyor...")
        
        # Satış verisinde müşteri bilgisi varsa kullan, yoksa simüle et
        if 'customer_id' not in self.sales.columns:
            # Müşteri bilgisi yoksa simüle et
            np.random.seed(42)
            self.sales['customer_id'] = np.random.randint(1, 1001, size=len(self.sales))
        
        # Günlük bazda müşteri sepetleri
        daily_baskets = self.sales.groupby(['date', 'customer_id']).agg({
            'product_id': lambda x: list(x),
            'quantity_sold': 'sum',
            'total_revenue': 'sum'
        }).reset_index()
        
        # Sepet büyüklüğü analizi
        daily_baskets['basket_size'] = daily_baskets['product_id'].apply(len)
        
        print(f"\n📊 Sepet Analizi Özeti:")
        basket_summary = daily_baskets.groupby('basket_size').agg({
            'customer_id': 'count',
            'total_revenue': 'mean'
        }).round(2)
        
        basket_summary.columns = ['Sepet Sayısı', 'Ortalama Gelir']
        print(basket_summary.head(10))
        
        # En popüler ürün kombinasyonları (basit analiz)
        all_products = []
        for products in daily_baskets['product_id']:
            if len(products) > 1:
                for i in range(len(products)):
                    for j in range(i+1, len(products)):
                        all_products.append(tuple(sorted([products[i], products[j]])))
        
        if all_products:
            from collections import Counter
            product_pairs = Counter(all_products)
            
            # En çok birlikte satılan ürün çiftleri
            print(f"\n🤝 En Çok Birlikte Satılan Ürün Çiftleri:")
            top_pairs = product_pairs.most_common(10)
            
            for i, (pair, count) in enumerate(top_pairs, 1):
                product1 = self.products[self.products['product_id'] == pair[0]]['product_name'].iloc[0]
                product2 = self.products[self.products['product_id'] == pair[1]]['product_name'].iloc[0]
                print(f"{i}. {product1} + {product2} ({count} kez)")
        
        # Kategori bazında sepet analizi
        sales_with_category = self.sales.merge(
            self.products[['product_id', 'category']], 
            on='product_id', 
            how='left'
        )
        
        category_baskets = sales_with_category.groupby(['date', 'customer_id']).agg({
            'category': 'nunique',
            'total_revenue': 'sum'
        }).reset_index()
        
        category_baskets.columns = ['date', 'customer_id', 'category_count', 'total_revenue']
        
        print(f"\n🏷️ Kategori Bazında Sepet Analizi:")
        category_basket_summary = category_baskets.groupby('category_count').agg({
            'customer_id': 'count',
            'total_revenue': 'mean'
        }).round(2)
        
        category_basket_summary.columns = ['Sepet Sayısı', 'Ortalama Gelir']
        print(category_basket_summary)
        
        return daily_baskets, category_baskets
    
    def generate_recommendations(self, abc_data, eoq_data, supplier_performance, stock_analysis):
        """Optimizasyon önerileri oluştur"""
        print("\n💡 Stok Optimizasyon Önerileri:")
        
        recommendations = []
        
        # ABC bazlı öneriler
        a_products = abc_data[abc_data['abc_category'] == 'A']
        if len(a_products) > 0:
            recommendations.append(f"🔴 A Kategorisi Ürünler ({len(a_products)} adet): Sıkı stok takibi yapın, güvenlik stoku tutun")
        
        # Kritik stok önerileri
        critical_count = len(stock_analysis[stock_analysis['stock_status'] == 'Kritik Seviye'])
        if critical_count > 0:
            recommendations.append(f"🚨 {critical_count} ürün kritik seviyede: Acil sipariş verin")
        
        # Tedarikçi önerileri
        high_risk_suppliers = supplier_performance[supplier_performance['risk_score'] > 0.2]
        if len(high_risk_suppliers) > 0:
            recommendations.append(f"⚠️ {len(high_risk_suppliers)} yüksek riskli tedarikçi: Alternatif tedarikçiler araştırın")
        
        # EOQ optimizasyonu
        avg_eoq = eoq_data['eoq'].mean()
        recommendations.append(f"📦 Ortalama EOQ: {avg_eoq:.0f} adet - Sipariş miktarlarını optimize edin")
        
        # Mevsimsellik önerileri
        recommendations.append("📅 Mevsimsel ürünler için önceden stok planlaması yapın")
        
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
        
        return recommendations
    
    def run_complete_analysis(self):
        """Tüm analizleri çalıştır"""
        print("🚀 Perakende Stok Optimizasyon Analizi Başlıyor...")
        print("=" * 60)
        
        # Veri yükle
        self.load_data()
        
        # Temel analizleri çalıştır
        abc_data = self.abc_analysis()
        eoq_data = self.eoq_analysis()
        monthly_sales, category_monthly = self.seasonality_trend_analysis()
        supplier_performance = self.supplier_performance_analysis()
        stock_analysis = self.stock_level_optimization()
        
        # Yeni eklenen analizleri çalıştır
        turnover_analysis = self.stock_turnover_analysis()
        demand_forecast = self.demand_forecasting()
        branch_performance, branch_category_summary = self.branch_analysis()
        profitability_analysis = self.product_profitability_analysis()
        stockout_analysis, critical_stock = self.stockout_analysis()
        daily_baskets, category_baskets = self.basket_analysis()
        
        # Öneriler oluştur
        recommendations = self.generate_recommendations(abc_data, eoq_data, supplier_performance, stock_analysis)
        
        print("\n" + "=" * 60)
        print("✅ Tüm analizler tamamlandı!")
        print("📊 Sonuçlar yukarıda özetlenmiştir.")
        
        return {
            'abc_data': abc_data,
            'eoq_data': eoq_data,
            'monthly_sales': monthly_sales,
            'supplier_performance': supplier_performance,
            'stock_analysis': stock_analysis,
            'turnover_analysis': turnover_analysis,
            'demand_forecast': demand_forecast,
            'branch_performance': branch_performance,
            'profitability_analysis': profitability_analysis,
            'stockout_analysis': stockout_analysis,
            'daily_baskets': daily_baskets,
            'recommendations': recommendations
        }

if __name__ == "__main__":
    # Analiz başlat
    analyzer = StockOptimizationAnalyzer()
    results = analyzer.run_complete_analysis()
