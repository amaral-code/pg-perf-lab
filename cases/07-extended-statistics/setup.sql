create statistics if not exists lab.users_city_state (dependencies, mcv) on city, state from lab.users;
analyze lab.users;
