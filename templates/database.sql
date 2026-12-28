-- Création de la base de données
CREATE DATABASE IF NOT EXISTS yoonu_marche;
USE yoonu_marche;

-- Table des utilisateurs (clients, fournisseurs, admin)
CREATE TABLE utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    mot_de_passe VARCHAR(255) NOT NULL,
    role ENUM('client', 'fournisseur', 'admin') NOT NULL,
    telephone VARCHAR(20),
    date_inscription DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Table des produits
CREATE TABLE produits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    description TEXT,
    prix DECIMAL(10, 2) NOT NULL,
    quantite INT NOT NULL DEFAULT 0,
    photo VARCHAR(255),
    fournisseur_id INT,
    FOREIGN KEY (fournisseur_id) REFERENCES utilisateurs(id) ON DELETE SET NULL
);

-- Table des commandes
CREATE TABLE commandes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT,
    produit_id INT,
    quantite INT NOT NULL,
    montant_total DECIMAL(10, 2) NOT NULL,
    statut ENUM('en_attente', 'confirmée', 'livrée', 'annulée') DEFAULT 'en_attente',
    date_commande DATETIME DEFAULT CURRENT_TIMESTAMP,
    adresse_livraison TEXT,
    FOREIGN KEY (client_id) REFERENCES utilisateurs(id) ON DELETE SET NULL,
    FOREIGN KEY (produit_id) REFERENCES produits(id) ON DELETE SET NULL
);

-- Table des commissions
CREATE TABLE commissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    commande_id INT,
    montant_commission DECIMAL(10, 2) NOT NULL,
    montant_fournisseur DECIMAL(10, 2) NOT NULL,
    date_reversement DATETIME,
    FOREIGN KEY (commande_id) REFERENCES commandes(id) ON DELETE CASCADE
);
