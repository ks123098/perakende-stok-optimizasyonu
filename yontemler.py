import pandas as pd
import numpy as np

# ---------------- ABC Analizi ----------------
def abc_analysis(df, value_col, id_col):
    """
    Bir veri setinde (ör. ürünler) değer sütununa göre ABC analizi yapar.
    Args:
        df (pd.DataFrame): Analiz yapılacak veri seti
        value_col (str): Değer (ör. toplam satış, stok maliyeti) sütunu
        id_col (str): Ürün/nesne kimlik sütunu
    Returns:
        pd.DataFrame: Her satır için ABC kategorisi ve kümülatif yüzdeler
    
    Örnek:
        >>> df = pd.DataFrame({'urun_id': [1,2,3], 'satis': [1000, 500, 100]})
        >>> abc_analysis(df, value_col='satis', id_col='urun_id')
        urun_id  satis abc_category  cumulative_percentage
        0        1   1000            A                61.538462
        1        2    500            A                92.307692
        2        3    100            C               100.000000
    """
    df = df.copy()
    df = df.sort_values(value_col, ascending=False)
    total = df[value_col].sum()
    df['value_percentage'] = (df[value_col] / total) * 100
    df['cumulative_percentage'] = df['value_percentage'].cumsum()
    def categorize(cum):
        if cum <= 80:
            return 'A'
        elif cum <= 95:
            return 'B'
        else:
            return 'C'
    df['abc_category'] = df['cumulative_percentage'].apply(categorize)
    return df[[id_col, value_col, 'abc_category', 'cumulative_percentage']]

# ---------------- EOQ Analizi ----------------
def eoq_analysis(demand, ordering_cost, holding_cost):
    """
    EOQ (Economic Order Quantity) analizi yapar.
    Args:
        demand (float): Yıllık talep miktarı
        ordering_cost (float): Sipariş başına maliyet
        holding_cost (float): Birim başına yıllık stok tutma maliyeti
    Returns:
        float: EOQ (optimal sipariş miktarı)
    
    Örnek:
        >>> eoq_analysis(demand=1000, ordering_cost=50, holding_cost=10)
        100.0
    """
    return np.sqrt((2 * demand * ordering_cost) / holding_cost)

# ---------------- Mevsimsellik ve Trend Analizi ----------------
def seasonality_trend_analysis(df, date_col, value_col, freq='M'):
    """
    Zaman serisi veri setinde mevsimsellik ve trend analizi yapar.
    Args:
        df (pd.DataFrame): Zaman serisi veri seti
        date_col (str): Tarih sütunu
        value_col (str): Analiz edilecek değer sütunu (ör. satış)
        freq (str): Periyot (varsayılan 'M' - aylık)
    Returns:
        pd.DataFrame: Dönemsel ortalamalar ve trend
    
    Örnek:
        >>> df = pd.DataFrame({'tarih': pd.date_range('2024-01-01', periods=6, freq='M'), 'satis': [10,20,30,40,50,60]})
        >>> seasonality_trend_analysis(df, date_col='tarih', value_col='satis')
        tarih
        2024-01-31    10.0
        2024-02-29    20.0
        2024-03-31    30.0
        2024-04-30    40.0
        2024-05-31    50.0
        2024-06-30    60.0
        Freq: M, Name: satis, dtype: float64
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df.set_index(date_col, inplace=True)
    period_avg = df[value_col].resample(freq).mean()
    return period_avg

# ---------------- Tedarikçi Performans Analizi ----------------
def supplier_performance(df, delivery_col, quality_col, cost_var_col):
    """
    Tedarikçi performansını teslimat oranı, kalite skoru ve maliyet sapmasına göre değerlendirir.
    Args:
        df (pd.DataFrame): Tedarikçi veri seti
        delivery_col (str): Teslimat oranı sütunu
        quality_col (str): Kalite skoru sütunu
        cost_var_col (str): Maliyet sapması sütunu
    Returns:
        pd.DataFrame: Tedarikçi risk skorları ve özet metrikler
    
    Örnek:
        >>> df = pd.DataFrame({'tedarikci': ['A','B'], 'teslimat': [0.9,0.8], 'kalite': [0.95,0.85], 'maliyet_sapma': [0.01,0.03]})
        >>> supplier_performance(df, 'teslimat', 'kalite', 'maliyet_sapma')
          tedarikci  teslimat  kalite  maliyet_sapma  risk_score
        0         A      0.90    0.95           0.01    0.065000
        1         B      0.80    0.85           0.03    0.155000
    """
    df = df.copy()
    df['risk_score'] = (1 - df[delivery_col]) * 0.4 + (1 - df[quality_col]) * 0.3 + abs(df[cost_var_col]) * 0.3
    return df

# ---------------- Stok Seviyesi Analizi ----------------
def stock_level_analysis(df, current_col, min_col, max_col):
    """
    Ürünlerin mevcut stok seviyesini minimum ve maksimum ile karşılaştırır.
    Args:
        df (pd.DataFrame): Stok veri seti
        current_col (str): Mevcut stok sütunu
        min_col (str): Minimum stok sütunu
        max_col (str): Maksimum stok sütunu
    Returns:
        pd.DataFrame: Stok durumu (Kritik, Normal, Aşırı)
    
    Örnek:
        >>> df = pd.DataFrame({'stok': [5,50,200], 'min': [10,10,10], 'max': [100,100,100]})
        >>> stock_level_analysis(df, 'stok', 'min', 'max')
           stok  min  max stock_status
        0     5   10  100       Kritik
        1    50   10  100       Normal
        2   200   10  100        Aşırı
    """
    df = df.copy()
    df['stock_status'] = np.where(
        df[current_col] <= df[min_col], 'Kritik',
        np.where(df[current_col] >= df[max_col], 'Aşırı', 'Normal')
    )
    return df[[current_col, min_col, max_col, 'stock_status']]

# ---------------- Stok Devir Hızı Analizi ----------------
def stock_turnover_analysis(sales, avg_stock):
    """
    Stok devir hızı (turnover) hesaplar.
    Args:
        sales (float): Yıllık satış miktarı
        avg_stock (float): Ortalama stok seviyesi
    Returns:
        float: Stok devir hızı
    
    Örnek:
        >>> stock_turnover_analysis(sales=1000, avg_stock=200)
        5.0
    """
    if avg_stock == 0:
        return np.nan
    return sales / avg_stock

# ---------------- Talep Tahmini (Basit Ortalama) ----------------
def demand_forecast(df, value_col, date_col, window=3):
    """
    Son N dönemlik ortalama ile basit talep tahmini yapar.
    Args:
        df (pd.DataFrame): Zaman serisi veri seti
        value_col (str): Talep/satış sütunu
        date_col (str): Tarih sütunu
        window (int): Kaç dönemlik ortalama alınacak
    Returns:
        float: Tahmini talep
    
    Örnek:
        >>> df = pd.DataFrame({'tarih': pd.date_range('2024-01-01', periods=6, freq='M'), 'satis': [10,20,30,40,50,60]})
        >>> demand_forecast(df, value_col='satis', date_col='tarih', window=3)
        50.0
    """
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col)
    return df[value_col].tail(window).mean()

# ---------------- Şube Bazlı Analiz ----------------
def branch_performance(df, branch_col, value_col):
    """
    Şube bazında toplam değer (satış, gelir vs.) hesaplar.
    Args:
        df (pd.DataFrame): Veri seti
        branch_col (str): Şube/lokasyon sütunu
        value_col (str): Analiz edilecek değer sütunu
    Returns:
        pd.DataFrame: Şube bazında toplam değerler
    
    Örnek:
        >>> df = pd.DataFrame({'sube': ['A','A','B'], 'satis': [10,20,30]})
        >>> branch_performance(df, branch_col='sube', value_col='satis')
          sube  satis
        0    A     30
        1    B     30
    """
    return df.groupby(branch_col)[value_col].sum().reset_index()

# ---------------- Karlılık Analizi ----------------
def profitability_analysis(df, revenue_col, cost_col):
    """
    Ürünlerin brüt kâr marjını ve toplam kârını hesaplar.
    Args:
        df (pd.DataFrame): Ürün veya satış veri seti
        revenue_col (str): Gelir sütunu
        cost_col (str): Maliyet sütunu
    Returns:
        pd.DataFrame: Kâr marjı ve toplam kâr
    
    Örnek:
        >>> df = pd.DataFrame({'gelir': [100,200], 'maliyet': [60,120]})
        >>> profitability_analysis(df, revenue_col='gelir', cost_col='maliyet')
           gelir  maliyet  total_profit  profit_margin
        0    100       60           40           40.0
        1    200      120           80           40.0
    """
    df = df.copy()
    df['total_profit'] = df[revenue_col] - df[cost_col]
    df['profit_margin'] = (df['total_profit'] / df[revenue_col]) * 100
    return df[[revenue_col, cost_col, 'total_profit', 'profit_margin']]

# ---------------- Stoksuzluk Analizi ----------------
def stockout_analysis(df, stock_col, min_col):
    """
    Stoksuzluk riskini ve olaylarını analiz eder.
    Args:
        df (pd.DataFrame): Stok veri seti
        stock_col (str): Mevcut stok sütunu
        min_col (str): Minimum stok sütunu
    Returns:
        pd.DataFrame: Stoksuzluk riski ve risk kategorisi
    
    Örnek:
        >>> df = pd.DataFrame({'stok': [0, 5, 10], 'min': [10, 10, 10]})
        >>> stockout_analysis(df, stock_col='stok', min_col='min')
           stok  min  stockout_risk stockout_risk_category
        0     0   10            1.0                 Yüksek
        1     5   10            0.5                 Orta
        2    10   10            0.0                    Yok
    """
    df = df.copy()
    df['stockout_risk'] = (df[min_col] - df[stock_col]) / df[min_col]
    df['stockout_risk'] = df['stockout_risk'].clip(lower=0)
    def risk_cat(risk):
        if risk > 0.5:
            return 'Yüksek'
        elif risk > 0.2:
            return 'Orta'
        elif risk > 0:
            return 'Düşük'
        else:
            return 'Yok'
    df['stockout_risk_category'] = df['stockout_risk'].apply(risk_cat)
    return df[[stock_col, min_col, 'stockout_risk', 'stockout_risk_category']]

# ---------------- Müşteri Sepeti Analizi ----------------
def basket_analysis(df, customer_col, date_col, product_col):
    """
    Müşteri sepeti analizi: Birlikte alınan ürünleri ve sepet büyüklüklerini analiz eder.
    Args:
        df (pd.DataFrame): Satış veri seti
        customer_col (str): Müşteri kimlik sütunu
        date_col (str): Satış tarihi sütunu
        product_col (str): Ürün kimlik sütunu
    Returns:
        pd.DataFrame: Sepet büyüklükleri ve ürün kombinasyonları
    
    Örnek:
        >>> df = pd.DataFrame({'musteri': [1,1,2], 'tarih': ['2024-01-01','2024-01-01','2024-01-02'], 'urun': ['A','B','C']})
        >>> basket_analysis(df, customer_col='musteri', date_col='tarih', product_col='urun')
           musteri       tarih   urun basket_size
        0        1 2024-01-01  [A, B]           2
        1        2 2024-01-02    [C]           1
    """
    baskets = df.groupby([customer_col, date_col])[product_col].apply(list).reset_index()
    baskets['basket_size'] = baskets[product_col].apply(len)
    return baskets 