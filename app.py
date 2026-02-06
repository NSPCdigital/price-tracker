from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import threading
import time
from scraper import PriceScraper

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///price_tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-12345'

db = SQLAlchemy(app)

# MODELE BAZY DANYCH
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    url = db.Column(db.String(500), nullable=False, unique=True)
    target_price = db.Column(db.Float)
    current_price = db.Column(db.Float)
    lowest_price = db.Column(db.Float)
    last_checked = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    price_history = db.relationship('PriceHistory', backref='product', lazy=True, cascade='all, delete-orphan')

class PriceHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# TWORZENIE TABEL
with app.app_context():
    db.create_all()

# FUNKCJE POMOCNICZE
def check_price(product_id):
    """Sprawdza aktualną cenę produktu"""
    with app.app_context():
        product = Product.query.get(product_id)
        if not product or not product.is_active:
            return
        
        print(f"\n🔍 Sprawdzam: {product.name}")
        
        try:
            with PriceScraper() as scraper:
                price, name = scraper.get_price(product.url)
                
                if price:
                    # Aktualizuj produkt
                    product.current_price = price
                    product.last_checked = datetime.utcnow()
                    
                    # Aktualizuj najniższą cenę
                    if not product.lowest_price or price < product.lowest_price:
                        product.lowest_price = price
                    
                    # Dodaj do historii
                    history = PriceHistory(product_id=product.id, price=price)
                    db.session.add(history)
                    
                    # Sprawdź alert cenowy
                    if product.target_price and price <= product.target_price:
                        print(f"🎯 ALERT! Cena spadła poniżej progu: {price} zł")
                    
                    db.session.commit()
                    print(f"✅ Zaktualizowano: {price} zł")
                else:
                    print(f"❌ Nie udało się pobrać ceny")
        except Exception as e:
            print(f"❌ Błąd: {e}")

def check_all_prices():
    """Sprawdza ceny wszystkich produktów"""
    with app.app_context():
        products = Product.query.filter_by(is_active=True).all()
        print(f"\n📊 Sprawdzam {len(products)} produktów...")
        
        for product in products:
            check_price(product.id)
            time.sleep(5)  # Przerwa między requestami
        
        print("✅ Zakończono sprawdzanie")

# TRASY (ROUTES)
@app.route('/')
def index():
    """Strona główna - lista produktów"""
    products = Product.query.all()
    return render_template('index.html', products=products)

@app.route('/add', methods=['POST'])
def add_product():
    """Dodaje nowy produkt"""
    url = request.form.get('url')
    target_price = request.form.get('target_price')
    
    if not url:
        return redirect(url_for('index'))
    
    # Sprawdź czy produkt już istnieje
    existing = Product.query.filter_by(url=url).first()
    if existing:
        return redirect(url_for('index'))
    
    # Pobierz początkową cenę
    try:
        with PriceScraper() as scraper:
            price, name = scraper.get_price(url)
            
            if price and name:
                product = Product(
                    name=name,
                    url=url,
                    current_price=price,
                    lowest_price=price,
                    target_price=float(target_price) if target_price else None,
                    last_checked=datetime.utcnow()
                )
                
                db.session.add(product)
                db.session.commit()
                
                # Dodaj pierwszą cenę do historii
                history = PriceHistory(product_id=product.id, price=price)
                db.session.add(history)
                db.session.commit()
                
                print(f"✅ Dodano produkt: {name}")
    except Exception as e:
        print(f"❌ Błąd dodawania: {e}")
    
    return redirect(url_for('index'))

@app.route('/delete/<int:product_id>')
def delete_product(product_id):
    """Usuwa produkt"""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/toggle/<int:product_id>')
def toggle_product(product_id):
    """Włącza/wyłącza śledzenie"""
    product = Product.query.get_or_404(product_id)
    product.is_active = not product.is_active
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/check/<int:product_id>')
def check_single(product_id):
    """Sprawdza cenę pojedynczego produktu"""
    threading.Thread(target=check_price, args=(product_id,)).start()
    return redirect(url_for('index'))

@app.route('/check_all')
def check_all():
    """Sprawdza wszystkie ceny"""
    threading.Thread(target=check_all_prices).start()
    return redirect(url_for('index'))

@app.route('/api/history/<int:product_id>')
def get_history(product_id):
    """API - zwraca historię cen"""
    history = PriceHistory.query.filter_by(product_id=product_id).order_by(PriceHistory.timestamp).all()
    
    data = [{
        'price': h.price,
        'timestamp': h.timestamp.strftime('%Y-%m-%d %H:%M')
    } for h in history]
    
    return jsonify(data)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 PRICE TRACKER")
    print("="*60)
    print("\n📌 Otwórz przeglądarkę: http://localhost:5000\n")
    app.run(debug=True, port=5000)