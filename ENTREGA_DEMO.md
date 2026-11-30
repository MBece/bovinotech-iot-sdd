# 📦 Entrega Final: Demo de IA Resolviendo el Problema - BovinoTech IoT

## 🔗 Repositorio
https://github.com/MBece/bovinotech-iot-sdd.git

## 🎥 Video de la Demostración
[PEGAR AQUÍ EL LINK DE TU VIDEO DE 1 MINUTO]

## 🚀 Cómo probar la IA en vivo (Toma 1 minuto)
1. Iniciar el backend: Abrir terminal en la carpeta `backend` y ejecutar:  
   `uvicorn app.main:app --reload`
2. Abrir en el navegador: http://127.0.0.1:8000/docs
3. Buscar el endpoint: `POST /demo-ia-veterinaria`
4. Dar clic en "Try it out", pegar el JSON de prueba y dar "Execute".
5. **Resultado:** La IA analiza los síntomas, sugiere una acción y aplica automáticamente la regla de negocio de "Enviar a cola de revisión humana" (Constitución del proyecto).