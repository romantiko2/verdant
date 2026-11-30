insert into categories (id, name, slug) values
  ('10000000-0000-4000-8000-000000000001', 'Audio', 'audio'),
  ('10000000-0000-4000-8000-000000000002', 'Workspace', 'workspace'),
  ('10000000-0000-4000-8000-000000000003', 'Lifestyle', 'lifestyle')
on conflict (id) do nothing;

insert into products (id, category_id, name, description, price_cents, image_url, stock, is_active) values
  ('20000000-0000-4000-8000-000000000001', '10000000-0000-4000-8000-000000000001', 'Studio Headphones', 'Soft over-ear headphones with all-day comfort.', 499500, '/products/headphones.svg', 25, '1'),
  ('20000000-0000-4000-8000-000000000002', '10000000-0000-4000-8000-000000000001', 'Pocket Speaker', 'Compact speaker with surprisingly big sound.', 289500, '/products/speaker.svg', 40, '1'),
  ('20000000-0000-4000-8000-000000000003', '10000000-0000-4000-8000-000000000002', 'Desk Lamp', 'Warm, flicker-free light for long study sessions.', 179500, '/products/lamp.svg', 32, '1'),
  ('20000000-0000-4000-8000-000000000004', '10000000-0000-4000-8000-000000000002', 'Notebook Set', 'Three dotted notebooks for ideas and plans.', 125000, '/products/notebook.svg', 60, '1'),
  ('20000000-0000-4000-8000-000000000005', '10000000-0000-4000-8000-000000000003', 'Canvas Tote', 'Lightweight everyday bag with a roomy pocket.', 350000, '/products/tote.svg', 18, '1'),
  ('20000000-0000-4000-8000-000000000006', '10000000-0000-4000-8000-000000000003', 'Steel Bottle', 'Keeps drinks cold for hours. 500 ml.', 199500, '/products/bottle.svg', 45, '1')
on conflict (id) do nothing;
