**Terminal 1 - Backend API:**
```bash
cd backend_api
python main.py
```
Backend will start at `http://localhost:8000`

**Terminal 2 - Dashboard:**
```bash
cd dashboard
python -m http.server 8080
```
Dashboard will be at `http://localhost:8080`

**Terminal 3 - Edge Detection:**
```bash
cd edge
python edge_inference.py --mode webcam --language english