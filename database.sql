BEGIN TRANSACTION;
CREATE TABLE booking (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	slot_id INTEGER NOT NULL, 
	note VARCHAR(100) NOT NULL, 
	state VARCHAR(12) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (user_id, slot_id), 
	CHECK (state IN ('reserved','completed')), 
	FOREIGN KEY(user_id) REFERENCES user (id), 
	FOREIGN KEY(slot_id) REFERENCES slot (id)
);
CREATE TABLE notice (
	id INTEGER NOT NULL, 
	title VARCHAR(80) NOT NULL, 
	body TEXT NOT NULL, 
	PRIMARY KEY (id)
);
INSERT INTO "notice" VALUES(1,'社区服务窗口开放预约','选择服务后可预约上午场次；办理完成后可提交评价。');
CREATE TABLE review (
	id INTEGER NOT NULL, 
	booking_id INTEGER NOT NULL, 
	body VARCHAR(200) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (booking_id), 
	FOREIGN KEY(booking_id) REFERENCES booking (id)
);
CREATE TABLE service (
	id INTEGER NOT NULL, 
	category VARCHAR(40) NOT NULL, 
	name VARCHAR(60) NOT NULL, 
	detail TEXT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
);
INSERT INTO "service" VALUES(1,'生活缴费','有线电视费','有线电视费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(2,'生活缴费','水费','水费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(3,'生活缴费','电费','电费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(4,'生活缴费','燃气费','燃气费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(5,'生活缴费','一卡通费','一卡通费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(6,'生活缴费','手机缴费','手机缴费提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(7,'预约挂号','社区门诊挂号','社区门诊挂号提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(8,'公交服务','公交线路咨询','公交线路咨询提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(9,'天气预报','天气信息咨询','天气信息咨询提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(10,'常用电话','日常生活','日常生活提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(11,'常用电话','公安工商','公安工商提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(12,'常用电话','快递服务','快递服务提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(13,'常用电话','购物电话','购物电话提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(14,'常用电话','公交咨询','公交咨询提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(15,'常用电话','医院电话','医院电话提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(16,'常用电话','银行保险','银行保险提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(17,'常用电话','交通运输','交通运输提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(18,'常用电话','家政服务','家政服务提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(19,'违章查询','违章查询咨询','违章查询咨询提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(20,'社保服务','社保业务咨询','社保业务咨询提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(21,'交通服务','航空服务','航空服务提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(22,'交通服务','铁路服务','铁路服务提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(23,'交通服务','长途车服务','长途车服务提供社区窗口咨询，可选择场次预约办理。');
INSERT INTO "service" VALUES(24,'公积金服务','公积金业务咨询','公积金业务咨询提供社区窗口咨询，可选择场次预约办理。');
CREATE TABLE slot (
	id INTEGER NOT NULL, 
	service_id INTEGER NOT NULL, 
	label VARCHAR(40) NOT NULL, 
	capacity INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (capacity >= 0), 
	UNIQUE (service_id, label), 
	FOREIGN KEY(service_id) REFERENCES service (id)
);
INSERT INTO "slot" VALUES(1,1,'上午 09:00',3);
INSERT INTO "slot" VALUES(2,2,'上午 09:00',3);
INSERT INTO "slot" VALUES(3,3,'上午 09:00',3);
INSERT INTO "slot" VALUES(4,4,'上午 09:00',3);
INSERT INTO "slot" VALUES(5,5,'上午 09:00',3);
INSERT INTO "slot" VALUES(6,6,'上午 09:00',3);
INSERT INTO "slot" VALUES(7,7,'上午 09:00',3);
INSERT INTO "slot" VALUES(8,8,'上午 09:00',3);
INSERT INTO "slot" VALUES(9,9,'上午 09:00',3);
INSERT INTO "slot" VALUES(10,10,'上午 09:00',3);
INSERT INTO "slot" VALUES(11,11,'上午 09:00',3);
INSERT INTO "slot" VALUES(12,12,'上午 09:00',3);
INSERT INTO "slot" VALUES(13,13,'上午 09:00',3);
INSERT INTO "slot" VALUES(14,14,'上午 09:00',3);
INSERT INTO "slot" VALUES(15,15,'上午 09:00',3);
INSERT INTO "slot" VALUES(16,16,'上午 09:00',3);
INSERT INTO "slot" VALUES(17,17,'上午 09:00',3);
INSERT INTO "slot" VALUES(18,18,'上午 09:00',3);
INSERT INTO "slot" VALUES(19,19,'上午 09:00',3);
INSERT INTO "slot" VALUES(20,20,'上午 09:00',3);
INSERT INTO "slot" VALUES(21,21,'上午 09:00',3);
INSERT INTO "slot" VALUES(22,22,'上午 09:00',3);
INSERT INTO "slot" VALUES(23,23,'上午 09:00',3);
INSERT INTO "slot" VALUES(24,24,'上午 09:00',3);
CREATE TABLE user (
	id INTEGER NOT NULL, 
	username VARCHAR(20) NOT NULL, 
	email VARCHAR(100) NOT NULL, 
	phone VARCHAR(11) NOT NULL, 
	password_hash VARCHAR NOT NULL, 
	admin BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (email)
);
COMMIT;
