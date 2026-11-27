BEGIN TRANSACTION;
CREATE TABLE asset (
	id INTEGER NOT NULL, 
	type_id INTEGER NOT NULL, 
	name VARCHAR(150) NOT NULL, 
	description VARCHAR(500), 
	status VARCHAR(30) NOT NULL, 
	created_at DATETIME NOT NULL, 
	owner_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_asset_status CHECK (status IN ('новый','в работе','на проверке','на доработке','готов','архив')), 
	FOREIGN KEY(type_id) REFERENCES asset_type (id), 
	FOREIGN KEY(owner_id) REFERENCES user (id)
);
INSERT INTO "asset" VALUES(1,1,'Модель главного героя',NULL,'готов','2026-11-26 17:28:29.129886',2);
INSERT INTO "asset" VALUES(2,1,'Модель врага',NULL,'в работе','2026-11-26 17:28:29.129954',2);
INSERT INTO "asset" VALUES(3,2,'Текстура брони',NULL,'на проверке','2026-11-26 17:28:29.129987',2);
INSERT INTO "asset" VALUES(4,3,'Анимация бега',NULL,'новый','2026-11-26 17:28:29.130014',2);
INSERT INTO "asset" VALUES(5,4,'Звук выстрела',NULL,'готов','2026-11-26 17:28:29.130039',2);
INSERT INTO "asset" VALUES(6,5,'Сцена леса',NULL,'на доработке','2026-11-26 17:28:29.130065',2);
INSERT INTO "asset" VALUES(7,1,'Модель дерева',NULL,'готов','2026-11-26 17:28:29.130089',2);
INSERT INTO "asset" VALUES(8,2,'Текстура земли',NULL,'готов','2026-11-26 17:28:29.130115',2);
CREATE TABLE asset_dependency (
	asset_id INTEGER NOT NULL, 
	depends_on_id INTEGER NOT NULL, 
	PRIMARY KEY (asset_id, depends_on_id), 
	CONSTRAINT ck_no_self_dependency CHECK (asset_id <> depends_on_id), 
	FOREIGN KEY(asset_id) REFERENCES asset (id), 
	FOREIGN KEY(depends_on_id) REFERENCES asset (id)
);
INSERT INTO "asset_dependency" VALUES(4,1);
INSERT INTO "asset_dependency" VALUES(6,8);
CREATE TABLE asset_type (
	id INTEGER NOT NULL, 
	name VARCHAR(80) NOT NULL, 
	description VARCHAR(255), 
	PRIMARY KEY (id), 
	UNIQUE (name)
);
INSERT INTO "asset_type" VALUES(1,'Модель',NULL);
INSERT INTO "asset_type" VALUES(2,'Текстура',NULL);
INSERT INTO "asset_type" VALUES(3,'Анимация',NULL);
INSERT INTO "asset_type" VALUES(4,'Звук',NULL);
INSERT INTO "asset_type" VALUES(5,'Сцена',NULL);
CREATE TABLE asset_version (
	id INTEGER NOT NULL, 
	asset_id INTEGER NOT NULL, 
	version_number INTEGER NOT NULL, 
	file_uri VARCHAR(500) NOT NULL, 
	change_note VARCHAR(500), 
	created_at DATETIME NOT NULL, 
	approved BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_version UNIQUE (asset_id, version_number), 
	CONSTRAINT ck_version_positive CHECK (version_number > 0), 
	FOREIGN KEY(asset_id) REFERENCES asset (id)
);
INSERT INTO "asset_version" VALUES(1,1,1,'files/hero_v1.fbx',NULL,'2026-11-26 17:28:29.134616',1);
INSERT INTO "asset_version" VALUES(2,1,2,'files/hero_v2.fbx',NULL,'2026-11-26 17:28:29.134681',1);
INSERT INTO "asset_version" VALUES(3,2,1,'files/enemy_v1.fbx',NULL,'2026-11-26 17:28:29.134712',0);
INSERT INTO "asset_version" VALUES(4,3,1,'files/armor_v1.png',NULL,'2026-11-26 17:28:29.134739',0);
INSERT INTO "asset_version" VALUES(5,6,1,'files/forest_v1.unity',NULL,'2026-11-26 17:28:29.134763',0);
CREATE TABLE review (
	id INTEGER NOT NULL, 
	version_id INTEGER NOT NULL, 
	reviewer_id INTEGER NOT NULL, 
	decision VARCHAR(20) NOT NULL, 
	comment VARCHAR(500), 
	reviewed_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_review_decision CHECK (decision IN ('принять','доработать')), 
	FOREIGN KEY(version_id) REFERENCES asset_version (id), 
	FOREIGN KEY(reviewer_id) REFERENCES user (id)
);
INSERT INTO "review" VALUES(1,1,3,'принять','Ок','2026-11-26 17:28:29.139407');
INSERT INTO "review" VALUES(2,4,3,'доработать','Поправить разрешение текстуры','2026-11-26 17:28:29.139457');
CREATE TABLE task (
	id INTEGER NOT NULL, 
	asset_id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	description VARCHAR(500), 
	assignee_id INTEGER NOT NULL, 
	priority VARCHAR(10) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	due_date DATE, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_task_status CHECK (status IN ('открыта','в работе','на проверке','закрыта')), 
	CONSTRAINT ck_task_priority CHECK (priority IN ('низкий','средний','высокий')), 
	FOREIGN KEY(asset_id) REFERENCES asset (id), 
	FOREIGN KEY(assignee_id) REFERENCES user (id)
);
INSERT INTO "task" VALUES(1,2,'Доделать модель врага',NULL,2,'высокий','в работе','2026-11-21');
INSERT INTO "task" VALUES(2,3,'Проверить текстуру брони',NULL,3,'средний','на проверке','2026-11-29');
INSERT INTO "task" VALUES(3,4,'Сделать анимацию бега',NULL,2,'высокий','открыта','2026-11-24');
CREATE TABLE user (
	id INTEGER NOT NULL, 
	display_name VARCHAR(100) NOT NULL, 
	email VARCHAR(150) NOT NULL, 
	role VARCHAR(30) NOT NULL, 
	active BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (email)
);
INSERT INTO "user" VALUES(1,'Анна Менеджер','anna@studio.ru','менеджер',1);
INSERT INTO "user" VALUES(2,'Иван Художник','ivan@studio.ru','исполнитель',1);
INSERT INTO "user" VALUES(3,'Пётр Ревьюер','petr@studio.ru','ревьюер',1);
INSERT INTO "user" VALUES(4,'Админ','admin@studio.ru','админ',1);
COMMIT;