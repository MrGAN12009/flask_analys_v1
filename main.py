import base64
import io
import os

import matplotlib
matplotlib.use("agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, flash, redirect, url_for
import pandas as pd




app = Flask(__name__)
secter_key = "secret_key"

UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    if 'file' not in request.files:
        flash("Файл не выбран!!")
        return redirect(request.url)

    file = request.files["file"]
    if file.filename == '':
        flash("Файл не выбран!!")
        return redirect(request.url)

    if file and file.filename.endswith(".csv"):
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)
        #почему не работало? Как идти с составными путями для flask url_for redirect
        return redirect(url_for(f'charts/{file.filename}'))
    else:
        flash("Выберите файл!!")
        return redirect(request.url)

@app.route("/charts/<filename>")
def charts(filename):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        df = pd.read_csv(file_path)

        #generate charts
        charts_data = create_charts(df)
        print('123')
        return render_template('charts.html',
                               charts=charts_data,
                               filename=filename,
                               data_info=df.describe().to_html())
    except Exception as ex:
        print(ex)
        flash(f"ошибка при обработке данных: {ex}")
        return redirect(url_for('index'))


def create_charts(df):
    charts = {}

    #отчёт по продажам по месяцам!
    if 'date' in df.columns and 'sales' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.to_period('M')
        monthly_sales = df.groupby('month')['sales'].sum()

        plt.figure(figsize=(10, 6))
        monthly_sales.plot(kind='line', marker='o')
        plt.title('Продажи по месяцам')
        plt.xlabel("Месяц")
        plt.ylabel("Продажи")
        plt.tight_layout()

        img = io.BytesIO()
        plt.savefig(img, format="png")
        img.seek(0)
        charts['monthly_sales'] = base64.b64encode(img.getvalue()).decode()
        plt.close()

    #топ товары
    if 'product' in df.columns and 'sales' in df.columns:
        top_products = df.groupby('product')['sales'].sum().nlargest(10)

        plt.figure(figsize=(10, 6))
        top_products.plot(kind='bar')
        plt.title('Топ 10 товаров по продажам')
        plt.xlabel("Товар")
        plt.ylabel("Продажам")
        plt.tight_layout()

        img = io.BytesIO()
        plt.savefig(img, format="png")
        img.seek(0)
        charts['top_products'] = base64.b64encode(img.getvalue()).decode()
        plt.close()

    #продажи по регионам
    if 'region' in df.columns and 'sales' in df.columns:
        regionsl_sales = df.groupby('region')['sales'].sum()

        plt.figure(figsize=(10, 6))
        regionsl_sales.plot(kind='pie')
        plt.title('Продажи по регионам')
        plt.ylabel("")
        plt.tight_layout()

        img = io.BytesIO()
        plt.savefig(img, format="png")
        img.seek(0)
        charts['regionsl_sales'] = base64.b64encode(img.getvalue()).decode()
        plt.close()

    return charts


if __name__ == '__main__':
    app.run(debug=True)