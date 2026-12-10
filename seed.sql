-- Sample data (made-up people). Dates are relative to now so the queries always show results.

INSERT INTO customers (full_name, email) VALUES
  ('Tendai Moyo',    'tendai.moyo@example.com'),
  ('Rudo Chikwanha', 'rudo.chikwanha@example.com'),
  ('Farai Ndlovu',   'farai.ndlovu@example.com'),
  ('Chipo Dube',     'chipo.dube@example.com');   -- has never sent a transfer

INSERT INTO recipients (customer_id, full_name, phone) VALUES
  (1, 'Memory Moyo',     '+263770000001'),
  (1, 'Tapiwa Moyo',     '+263770000002'),
  (2, 'Blessing Sibanda','+263770000003'),
  (3, 'Nyasha Ncube',    '+263770000004'),
  (3, 'Kudzai Ndlovu',   '+263770000005');

-- fee = max(2.00, 3% of amount); total = amount + fee
INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at) VALUES
  (1, 1,  10.00, 2.00,  12.00, 'PAID',      date_trunc('month', now()) + interval '1 hour'),
  (1, 1,  50.00, 2.00,  52.00, 'PENDING',   now() - interval '3 hours'),
  (1, 2, 100.00, 3.00, 103.00, 'PAID',      date_trunc('month', now()) + interval '2 hours'),
  (1, 2, 250.00, 7.50, 257.50, 'FAILED',    now() - interval '40 days'),
  (2, 3,  66.67, 2.00,  68.67, 'PENDING',   now() - interval '30 minutes'),
  (2, 3, 500.00,15.00, 515.00, 'PAID',      date_trunc('month', now()) + interval '3 hours'),
  (2, 3,  20.00, 2.00,  22.00, 'CANCELLED', now() - interval '2 days'),
  (3, 4,1000.00,30.00,1030.00, 'PENDING',   now() - interval '5 hours'),
  (3, 5,  75.50, 2.27,  77.77, 'PAID',      date_trunc('month', now()) + interval '4 hours'),
  (3, 4, 300.00, 9.00, 309.00, 'PAID',      now() - interval '70 days');
