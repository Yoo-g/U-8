USE toy_proj;

-- 1. 고객
DROP TABLE IF EXISTS crm_customer;
CREATE TABLE crm_customer (
  customer_id       BIGINT AUTO_INCREMENT PRIMARY KEY,
  name              VARCHAR(50)  NOT NULL,
  phone             VARCHAR(20)  UNIQUE,
  birthdate         DATE,
  gender            ENUM('M','F','U') DEFAULT 'U',
  first_visit_date  DATE,
  last_visit_date   DATE,
  is_regular        TINYINT(1) NOT NULL DEFAULT 0,
  memo              TEXT,
  created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_customer_birth (birthdate),
  INDEX idx_customer_name (name),
  INDEX idx_customer_phone (phone)
) ENGINE=InnoDB;

-- 2. 서비스
DROP TABLE IF EXISTS crm_service;
CREATE TABLE crm_service (
  service_id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  service_name  VARCHAR(50) NOT NULL,
  base_price    INT UNSIGNED NOT NULL,
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE KEY uk_service_name (service_name)
) ENGINE=InnoDB;

-- 3. 방문
DROP TABLE IF EXISTS crm_visit;
CREATE TABLE crm_visit (
  visit_id      BIGINT AUTO_INCREMENT PRIMARY KEY,
  customer_id   BIGINT NOT NULL,
  visited_at    DATETIME NOT NULL,
  note          VARCHAR(255),
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_visit_customer
    FOREIGN KEY (customer_id) REFERENCES crm_customer(customer_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  INDEX idx_visit_customer_date (customer_id, visited_at),
  INDEX idx_visit_date (visited_at)
) ENGINE=InnoDB;

-- 4. 방문 라인아이템
DROP TABLE IF EXISTS crm_visit_item;
CREATE TABLE crm_visit_item (
  visit_item_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  visit_id      BIGINT NOT NULL,
  service_id    BIGINT NOT NULL,
  qty           INT UNSIGNED NOT NULL DEFAULT 1,
  unit_price    INT UNSIGNED NOT NULL,
  line_total    INT GENERATED ALWAYS AS (qty * unit_price) STORED,
  CONSTRAINT fk_vi_visit
    FOREIGN KEY (visit_id) REFERENCES crm_visit(visit_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_vi_service
    FOREIGN KEY (service_id) REFERENCES crm_service(service_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  INDEX idx_vi_visit (visit_id)
) ENGINE=InnoDB;

-- 5. 결제
DROP TABLE IF EXISTS crm_payment;
CREATE TABLE crm_payment (
  payment_id   BIGINT AUTO_INCREMENT PRIMARY KEY,
  visit_id     BIGINT NOT NULL UNIQUE,
  amount       INT UNSIGNED NOT NULL,
  method       ENUM('CASH','CARD','ETC') NOT NULL,
  discount     INT UNSIGNED NOT NULL DEFAULT 0,
  paid_at      DATETIME NOT NULL,
  CONSTRAINT fk_payment_visit
    FOREIGN KEY (visit_id) REFERENCES crm_visit(visit_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  INDEX idx_payment_paidat (paid_at)
) ENGINE=InnoDB;

-- 방문 입력 시 고객의 첫/마지막 방문일 업데이트
DROP TRIGGER IF EXISTS trg_crm_visit_after_ins;
DELIMITER $$
CREATE TRIGGER trg_crm_visit_after_ins
AFTER INSERT ON crm_visit
FOR EACH ROW
BEGIN
  UPDATE crm_customer
  SET first_visit_date = COALESCE(first_visit_date, DATE(NEW.visited_at)),
      last_visit_date  = IF(last_visit_date IS NULL OR last_visit_date < DATE(NEW.visited_at),
                            DATE(NEW.visited_at), last_visit_date),
      is_regular       = 1
  WHERE customer_id = NEW.customer_id;
END$$
DELIMITER ;

USE toy_proj;

-- 기존 트리거 삭제  -- 3회 이상시 단골 등록
DROP TRIGGER IF EXISTS trg_crm_visit_after_ins;

DELIMITER $$
CREATE TRIGGER trg_crm_visit_after_ins
AFTER INSERT ON crm_visit
FOR EACH ROW
BEGIN
  DECLARE visit_count INT;

  -- 해당 고객의 누적 방문 횟수 계산
  SELECT COUNT(*) INTO visit_count
  FROM crm_visit
  WHERE customer_id = NEW.customer_id;

  -- 첫 방문일 & 마지막 방문일 업데이트
  UPDATE crm_customer
  SET first_visit_date = COALESCE(first_visit_date, DATE(NEW.visited_at)),
      last_visit_date  = IF(last_visit_date IS NULL OR last_visit_date < DATE(NEW.visited_at),
                            DATE(NEW.visited_at), last_visit_date),
      is_regular       = IF(visit_count >= 3, 1, 0) -- 3회 이상이면 단골
  WHERE customer_id = NEW.customer_id;
END$$
DELIMITER ;


USE toy_proj;

-- 서비스 마스터
INSERT INTO crm_service (service_name, base_price) VALUES
('커트(남)', 15000),
('커트(여)', 20000),
('염색', 60000),
('펌', 70000),
('드라이', 12000),
('클리닉', 50000)
ON DUPLICATE KEY UPDATE base_price=VALUES(base_price);

-- 고객 샘플
INSERT INTO crm_customer
(name, phone, birthdate, gender, memo, is_regular, first_visit_date, last_visit_date)
VALUES
('김단골', '010-1111-2222', '1985-05-20', 'F', '20년 단골, 갈색톤 선호', 1, '2005-06-01', '2025-08-01'),
('이신규', '010-3333-4444', '1992-03-14', 'M', '회사원, 점심시간 방문 잦음', 0, NULL, NULL),
('박지역', '010-5555-6666', '1978-11-02', 'F', '응암동 거주, 가족 3명 소개', 1, '2010-04-10', '2025-07-20')
ON DUPLICATE KEY UPDATE memo=VALUES(memo);

-- 방문 & 라인아이템 & 결제 (예시)
INSERT INTO crm_visit (customer_id, visited_at, note) VALUES
(1, '2025-07-20 15:10:00', '여름 커트 & 드라이'),
(3, '2025-07-25 11:00:00', '커트 + 염색'),
(1, '2025-08-01 10:30:00', '커트');

INSERT INTO crm_visit_item (visit_id, service_id, qty, unit_price) VALUES
(1, (SELECT service_id FROM crm_service WHERE service_name='커트(남)'), 1, 15000),
(1, (SELECT service_id FROM crm_service WHERE service_name='드라이'),   1, 12000),
(2, (SELECT service_id FROM crm_service WHERE service_name='커트(여)'), 1, 20000),
(2, (SELECT service_id FROM crm_service WHERE service_name='염색'),     1, 60000),
(3, (SELECT service_id FROM crm_service WHERE service_name='커트(남)'), 1, 15000);

INSERT INTO crm_payment (visit_id, amount, method, discount, paid_at) VALUES
(1, 27000, 'CARD', 0, '2025-07-20 15:35:00'),
(2, 80000, 'CASH', 0, '2025-07-25 12:10:00'),
(3, 15000, 'CARD', 0, '2025-08-01 10:50:00');


SELECT * FROM crm_customer
SELECT * FROM crm_payment
SELECT * FROM crm_service
SELECT * FROM crm_visit
SELECT * FROM crm_visit_item

SELECT customer_id, name, phone, birthdate
FROM crm_customer
WHERE birthdate IS NOT NULL
  AND MONTH(birthdate) = MONTH(CURRENT_DATE());
  
  
  SELECT c.customer_id, c.name, c.phone,
       COUNT(DISTINCT v.visit_id) AS visit_cnt,
       COALESCE(SUM(p.amount),0)  AS total_spent,
       MIN(v.visited_at)          AS first_visit,
       MAX(v.visited_at)          AS last_visit
FROM crm_customer c
LEFT JOIN crm_visit v    ON v.customer_id = c.customer_id
LEFT JOIN crm_payment p  ON p.visit_id    = v.visit_id
GROUP BY c.customer_id, c.name, c.phone
ORDER BY last_visit DESC;



USE toy_proj;

-- 안전하게 한 번 더: 서비스 마스터가 비어있다면 채우기
INSERT INTO crm_service (service_name, base_price) VALUES
('커트(남)', 15000),
('커트(여)', 20000),
('염색', 60000),
('펌', 70000),
('드라이', 12000),
('클리닉', 50000)
ON DUPLICATE KEY UPDATE base_price=VALUES(base_price);

DROP PROCEDURE IF EXISTS sp_seed_crm;
DELIMITER $$
CREATE PROCEDURE sp_seed_crm(IN p_customers INT, IN p_max_visits INT)
BEGIN
  DECLARE i INT DEFAULT 1;
  DECLARE j INT;
  DECLARE k INT;
  DECLARE v_customer_id BIGINT;
  DECLARE v_visit_id BIGINT;
  DECLARE v_service_id BIGINT;
  DECLARE v_price INT;
  DECLARE v_qty INT;
  DECLARE v_items INT;
  DECLARE v_amount INT;

  WHILE i <= p_customers DO
    -- 고객 생성 (전화번호 유니크 보장)
    INSERT INTO crm_customer
    (name, phone, birthdate, gender, memo, is_regular)
    VALUES (
      CONCAT('고객', LPAD(i, 3, '0')),
      CONCAT('010-1000-', LPAD(i, 4, '0')),
      DATE_ADD('1965-01-01', INTERVAL FLOOR(RAND()*18000) DAY),  -- 1965~2014 사이 임의 생일
      ELT(1+FLOOR(RAND()*3), 'M','F','U'),
      NULL,
      0
    );
    SET v_customer_id = LAST_INSERT_ID();

    -- 고객별 방문 수: 1 ~ p_max_visits
    SET j = 1;
    SET @num_visits = 1 + FLOOR(RAND()*p_max_visits);
    WHILE j <= @num_visits DO
      INSERT INTO crm_visit (customer_id, visited_at, note)
      VALUES (
        v_customer_id,
        DATE_SUB(NOW(), INTERVAL FLOOR(RAND()*420) DAY) + INTERVAL FLOOR(RAND()*10) HOUR,
        CONCAT('자동생성 방문 #', j)
      );
      SET v_visit_id = LAST_INSERT_ID();

      -- 방문별 서비스 라인아이템: 1~3개
      SET v_items = 1 + FLOOR(RAND()*3);
      SET k = 1;
      SET v_amount = 0;

      WHILE k <= v_items DO
        SELECT service_id, base_price
          INTO v_service_id, v_price
        FROM crm_service
        WHERE is_active=1
        ORDER BY RAND()
        LIMIT 1;

        SET v_qty = 1 + FLOOR(RAND()*2); -- 1~2개
        INSERT INTO crm_visit_item (visit_id, service_id, qty, unit_price)
        VALUES (v_visit_id, v_service_id, v_qty, v_price);

        SET v_amount = v_amount + v_qty * v_price;
        SET k = k + 1;
      END WHILE;

      INSERT INTO crm_payment (visit_id, amount, method, discount, paid_at)
      VALUES (
        v_visit_id,
        v_amount,
        ELT(1+FLOOR(RAND()*3), 'CASH','CARD','ETC'),
        0,
        (SELECT visited_at FROM crm_visit WHERE visit_id = v_visit_id)
      );

      SET j = j + 1;
    END WHILE;

    SET i = i + 1;
  END WHILE;
END$$
DELIMITER ;

-- 호출: 고객 100명, 고객당 최대 3회 방문 생성
CALL sp_seed_crm(100, 3);


SELECT * FROM crm_customer
SELECT * FROM crm_payment
SELECT * FROM crm_service
SELECT * FROM crm_visit
SELECT * FROM crm_visit_item

-- 고객 수
SELECT COUNT(*) AS customers FROM crm_customer;

-- 방문/결제 수
SELECT COUNT(*) AS visits FROM crm_visit;
SELECT COUNT(*) AS payments FROM crm_payment;

-- 상위 최근 방문 고객 10명
SELECT c.customer_id, c.name, c.phone, c.last_visit_date
FROM crm_customer c
ORDER BY c.last_visit_date DESC
LIMIT 10;

-- 월별 서비스 매출 TOP
SELECT DATE_FORMAT(v.visited_at, '%Y-%m') AS ym, s.service_name, SUM(vi.qty*vi.unit_price) AS sales
FROM crm_visit_item vi
JOIN crm_visit v   ON v.visit_id = vi.visit_id
JOIN crm_service s ON s.service_id = vi.service_id
GROUP BY ym, s.service_name
ORDER BY ym DESC, sales DESC
LIMIT 20;

