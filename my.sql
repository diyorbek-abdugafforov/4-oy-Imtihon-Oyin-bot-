-- Active: 1785581394680@@127.0.0.1@3306@oyintopbot
CREATE DATABASE oyintopbot;
use oyintopbot;
CREATE Table game(
    id int PRIMARY KEY AUTO_INCREMENT,
    nomi VARCHAR(100),
    turi VARCHAR(50),
    reyting INT,
    hajmi INT,
    yangilanish DATE,
    download_adress VARCHAR(255)
);

DROP Table game;

INSERT INTO game (nomi, turi, reyting, hajmi, yangilanish, download_adress) VALUES
("GTA 5", "Ekshen", 5, 100, "2023-10-01", "https://example.com/download"),
("Minecraft", "Sarguzasht", 4, 200, "2023-09-15", "https://example.com/download"),
("FIFA 23", "Sport", 3, 150, "2023-08-20", "https://example.com/download"),
("Tetris", "Pazl", 4, 120, "2023-07-10", "https://example.com/download"),
("Chess", "Strategiya", 5, 180, "2023-06-05", "https://example.com/download");


SELECT * from game;

