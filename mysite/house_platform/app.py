# -*- coding: utf-8 -*-
"""
Created on Thu Apr 16 11:42:21 2026

@author: 天堂鳥
"""

# app.py
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import uuid

app = Flask(__name__)
# 任務 E：資料庫建置 (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///houses.db'
db = SQLAlchemy(app)

class HouseListing(db.Model):
    __tablename__ = 'listings'
    ListingID = db.Column(db.String(50), primary_key=True)
    SourcePlatform = db.Column(db.String(20))
    OriginalURL = db.Column(db.String(500))
    Title = db.Column(db.String(200))
    Price = db.Column(db.Integer)
    City = db.Column(db.String(20))
    District = db.Column(db.String(20))
    Address = db.Column(db.String(200))
    PingSize = db.Column(db.Float)
    Layout = db.Column(db.String(50))

with app.app_context():
    db.create_all()

# 任務 F：後端 API 開發
@app.route('/api/search', methods=['GET'])
def search_houses():
    city = request.args.get('city')
    district = request.args.get('district')
    
    # 實際運作時，可先檢查資料庫是否有快取，若無則啟動爬蟲
    # 這裡演示直接從資料庫撈取
    results = HouseListing.query.filter_by(City=city, District=district).all()
    
    output = []
    for h in results:
        output.append({
            "ListingID": h.ListingID,
            "SourcePlatform": h.SourcePlatform,
            "Title": h.Title,
            "Price": h.Price,
            "Address": h.Address,
            "PingSize": h.PingSize,
            "Layout": h.Layout,
            "URL": h.OriginalURL
        })
    return jsonify(output)

if __name__ == '__main__':
    app.run(debug=True)