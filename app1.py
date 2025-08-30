from flask import Flask, request, render_template, redirect, url_for
import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import io ,base64


app=Flask(__name__)

API_KEY="bd8bd03a4027baa9eb41507754aee509"

@app.route('/', methods=["GET", "POST"])
def index():
    result1 = {}
    result2 = {}
    City=None
    data=None
    data2=None
    home=None
    home2=None
    if request.method == "POST":
        City = request.form.get("city")

        Lan_Lon = f"http://api.openweathermap.org/geo/1.0/direct?q={City}&limit=5&appid={API_KEY}"

        response = requests.get(Lan_Lon)
        data = response.json()

        if data:
            lat = data[0]['lat']
            lon = data[0]['lon']

            url1 = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
            response = requests.get(url1)
            data2 = response.json()
            # Assuming the response structure is: {'list': [{'components': {'co': ..., 'nh3': ...}}]}
            components = data2['list'][0]['components']
            main=data2['list'][0]['main']
            result1 = {
                "aqi" :main.get('aqi'),
                "co": components.get('co'),
                "nh3": components.get('nh3')
            }
    #code for the user location map    
    url="https://ipinfo.io/json"
    response=requests.get(url)
    home=response.json()
            
    if home:
        region=home["region"]
    
        location=home["loc"]
        lat,lon=location.split(",")
       
        url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
        response = requests.get(url)
        home2 = response.json()

        component=home2['list'][0]["components"]
        main=home2['list'][0]["main"]

        result2={
            "aqi" :main.get('aqi'),
            "co": component.get('co'),
            "nh3": component.get('nh3')
                    
        }
    

    aqi_home= result2.get('aqi',0)
    aqi_city= result1.get('aqi',0)

    labels = ["Your Location", "Searched City"]
    aqi_values = [aqi_home, aqi_city]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(labels, aqi_values, color=['blue', 'orange'])
    ax.set_ylabel("AQI")
    ax.set_title("Air Quality Index (AQI) Comparison")
    ax.set_yticks([0.5, 1, 1.5, 2, 2.5, 3])


    plt.tight_layout()

    img_buffer = io.BytesIO()
    plt.savefig(img_buffer,format="png")
    img_buffer.seek(0)
    img_data=base64.b64encode(img_buffer.read()).decode("utf-8")
    plt.close()

    return render_template("index.html",result1=result1,result2=result2,region=region,City=City,chart_data=img_data)
        

    
    ''''
    "index.html",
        result1=result1 if result1 else{"api":"n/a","co":'n/a',"nh3":"m/a"},
        result2=result2 if result2 else{"api":"n/a","co":'n/a',"nh3":"m/a"},
        region=locals().get("region", "Unknown"),
        city=locals().get("city", "Unknown"),
        City=locals().get("City", "Unknown")'''

if __name__=="__main__":
    app.run(debug=True)