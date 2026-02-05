from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'kelompok6_rahasia'

import networkx as nx
import matplotlib.pyplot as plt
import io
import base64

# --- DATASET AWAL (Bisa bertambah secara dinamis) ---
data_peta = {
    'Asep': ['Bagas', 'Haji'],
    'Bagas': ['Asep', 'Chelsea', 'Haji'],
    'Chelsea': ['Bagas', 'Doni', 'Ernest'],
    'Doni': ['Chelsea', 'Ernest', 'Fadil'],
    'Ernest': ['Chelsea', 'Doni', 'Gita'],
    'Fadil': ['Doni', 'Gita', 'Haji'],
    'Gita': ['Ernest', 'Fadil', 'Haji'],
    'Haji': ['Asep', 'Bagas', 'Fadil', 'Gita']
}

def bfs_lintasan_terpendek(graph, mulai, tujuan):
    explored = [] # Tabel visited untuk mencegah loop
    queue = [[mulai]] # Struktur data Queue (FIFO)
    if mulai == tujuan: return [mulai]
    while queue:
        jalur = queue.pop(0) # Mengambil elemen terdepan
        node = jalur[-1]
        if node not in explored:
            for neighbour in graph.get(node, []):
                new_path = list(jalur)
                new_path.append(neighbour)
                queue.append(new_path)
                if neighbour == tujuan: return new_path
            explored.append(node)
    return None

def generate_graph_image(path=None):
    plt.switch_backend('Agg') # Backend untuk server Flask
    fig, ax = plt.subplots(figsize=(8, 5))
    G = nx.Graph()
    for node, neighbors in data_peta.items():
        for neighbor in neighbors:
            G.add_edge(node, neighbor)
    
    pos = nx.spring_layout(G, seed=42)
    # Visualisasi Dasar
    nx.draw(G, pos, with_labels=True, node_color='#ADD8E6', node_size=2000, font_weight='bold')
    
    # Highlight jalur jika ditemukan
    if path:
        path_edges = list(zip(path, path[1:]))
        nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='#90EE90', node_size=2200)
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3)

    img = io.BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    img.seek(0)
    return base64.b64encode(img.getvalue()).decode()

@app.route('/', methods=['GET', 'POST'])
def index():
    jalur = None
    names = sorted(list(data_peta.keys()))
    
   # --- ANALISIS STATISTIK JARINGAN (ASA Analysis) ---
    G_analisis = nx.Graph()
    for node, neighbors in data_peta.items():
        for neighbor in neighbors:
            G_analisis.add_edge(node, neighbor)
            
    stats = {
        'total_users': G_analisis.number_of_nodes(),
        'total_koneksi': G_analisis.number_of_edges(),
        'density': round(nx.density(G_analisis), 3),
        
        'avg_separation': round(nx.average_shortest_path_length(G_analisis), 2) if nx.is_connected(G_analisis) else "N/A"
    }

    if request.method == 'POST':
        # FITUR: TAMBAH KONEKSI DINAMIS
        if 'tambah_user' in request.form:
            u1 = request.form.get('user_baru').strip().capitalize()
            u2 = request.form.get('teman_baru').strip().capitalize()
            if u1 and u2 and u1 != u2:
                if u1 not in data_peta: data_peta[u1] = []
                if u2 not in data_peta: data_peta[u2] = []
                if u2 not in data_peta[u1]:
                    data_peta[u1].append(u2)
                    data_peta[u2].append(u1)
            return redirect(url_for('index')) 

        # FITUR: CARI JALUR (BFS)
        asal = request.form.get('asal')
        tujuan = request.form.get('tujuan')
        jalur = bfs_lintasan_terpendek(data_peta, asal, tujuan)
        img_data = generate_graph_image(jalur)
    else:
        img_data = generate_graph_image()

    return render_template('index.html', names=names, jalur=jalur, img_data=img_data, stats=stats)

@app.route('/reset')
def reset():
    global data_peta
    # Kembalikan ke data awal atau bisa direset
    data_peta = {
        'Asep': ['Bagas', 'Haji'],
        'Bagas': ['Asep', 'Chelsea', 'Haji'],
        'Chelsea': ['Bagas', 'Doni', 'Ernest'],
        'Doni': ['Chelsea', 'Ernest', 'Fadil'],
        'Ernest': ['Chelsea', 'Doni', 'Gita'],
        'Fadil': ['Doni', 'Gita', 'Haji'],
        'Gita': ['Ernest', 'Fadil', 'Haji'],
        'Haji': ['Asep', 'Bagas', 'Fadil', 'Gita']
    }
    flash("Data jaringan telah direset ke pengaturan awal.", "info")
    return redirect(url_for('index'))
#-------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)