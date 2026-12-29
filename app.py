from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# Connexion à la base de données MySQL
db = mysql.connector.connect(
    host="hayabusa.proxy.rlwy.net",
    user="yoonu",
    password="Yoonu2026!",
    database="railway",
    port=32455,
    charset="utf8mb4",
    auth_plugin="caching_sha2_password"
)
# ──────────────────────────────────────────────
# ACCUEIL (catalogue + recherche)
# ──────────────────────────────────────────────
@app.route('/')
def accueil():
    search = request.args.get('search', '')
    cursor = db.cursor(dictionary=True)
    if search:
        cursor.execute("SELECT * FROM produits WHERE nom LIKE %s", ('%' + search + '%',))
    else:
        cursor.execute("SELECT * FROM produits")
    produits = cursor.fetchall()
    cursor.close()
    return render_template('index.html', produits=produits)

# ──────────────────────────────────────────────
# ENREGISTRER UNE COMMANDE (via WhatsApp)
# ──────────────────────────────────────────────
@app.route('/enregistrer_commande', methods=['POST'])
def enregistrer_commande():
    produit_id = int(request.form['produit_id'])
    quantite = int(request.form['quantite'])

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM produits WHERE id = %s", (produit_id,))
    produit = cursor.fetchone()
    cursor.close()

    if produit:
        montant_total = produit['prix'] * quantite
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO commandes (produit_id, quantite, montant_total, adresse_livraison) VALUES (%s, %s, %s, %s)",
            (produit_id, quantite, montant_total, "Commande via WhatsApp")
        )
        db.commit()
        cursor.close()

    return redirect('/')

# ──────────────────────────────────────────────
# ADMIN (tableau de bord + recherche)
# ──────────────────────────────────────────────
@app.route('/admin')
def admin():
    search = request.args.get('search', '')
    cursor = db.cursor(dictionary=True)
    if search:
        cursor.execute("""
            SELECT c.id, c.quantite, c.montant_total, c.statut, c.date_commande,
                   c.adresse_livraison, p.nom AS produit_nom
            FROM commandes c
            LEFT JOIN produits p ON c.produit_id = p.id
            WHERE p.nom LIKE %s
            ORDER BY c.date_commande DESC
        """, ('%' + search + '%',))
    else:
        cursor.execute("""
            SELECT c.id, c.quantite, c.montant_total, c.statut, c.date_commande,
                   c.adresse_livraison, p.nom AS produit_nom
            FROM commandes c
            LEFT JOIN produits p ON c.produit_id = p.id
            ORDER BY c.date_commande DESC
        """)
    commandes = cursor.fetchall()
    cursor.close()
    return render_template('admin.html', commandes=commandes)

# ──────────────────────────────────────────────
# CHANGER LE STATUT D'UNE COMMANDE
# ──────────────────────────────────────────────
@app.route('/admin/statut/<int:commande_id>/<string:nouveau_statut>')
def changer_statut(commande_id, nouveau_statut):
    mapping = {
        'en_attente': 'en_attente',
        'confirmee': 'confirmée',
        'livree': 'livrée',
        'annulee': 'annulée'
    }
    statut_final = mapping.get(nouveau_statut, nouveau_statut)

    cursor = db.cursor()
    cursor.execute("UPDATE commandes SET statut = %s WHERE id = %s", (statut_final, commande_id))
    db.commit()
    cursor.close()
    return redirect('/admin')

# ──────────────────────────────────────────────
# AJOUTER UN PRODUIT (depuis l'admin)
# ──────────────────────────────────────────────
@app.route('/admin/ajouter_produit', methods=['POST'])
def ajouter_produit():
    nom = request.form['nom']
    description = request.form['description']
    prix = float(request.form['prix'])
    quantite = int(request.form['quantite'])
    photo = request.form.get('photo', '')

    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO produits (nom, description, prix, quantite, photo) VALUES (%s, %s, %s, %s, %s)",
        (nom, description, prix, quantite, photo)
    )
    db.commit()
    cursor.close()
    return redirect('/admin')

# ──────────────────────────────────────────────
# FOURNISSEUR (optionnel)
# ──────────────────────────────────────────────
@app.route('/fournisseur', methods=['GET', 'POST'])
def fournisseur():
    if request.method == 'POST':
        nom = request.form['nom']
        description = request.form['description']
        prix = float(request.form['prix'])
        quantite = int(request.form['quantite'])

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO produits (nom, description, prix, quantite) VALUES (%s, %s, %s, %s)",
            (nom, description, prix, quantite)
        )
        db.commit()
        cursor.close()
        return redirect('/')
    return render_template('fournisseur.html')

# ──────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)