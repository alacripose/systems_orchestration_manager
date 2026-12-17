// Civilian enrichment: journal + daily digest, gentle plant care, shared play.
// One bridge and one live store: these routes work on the same chat.db the PWA already uses.
static std::string enrich_q(sqlite3* db, const std::string& sql, const std::vector<std::string>& binds) {
    for (int attempt = 0; attempt < 8; ++attempt) {
        sqlite3_stmt* st = nullptr;
        int rc = sqlite3_prepare_v2(db, sql.c_str(), -1, &st, nullptr);
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { if (st) sqlite3_finalize(st); usleep(150000); continue; }
        if (rc != SQLITE_OK) { if (st) sqlite3_finalize(st); return std::string(); }
        for (size_t i = 0; i < binds.size(); ++i) sqlite3_bind_text(st, static_cast<int>(i) + 1, binds[i].c_str(), -1, SQLITE_TRANSIENT);
        rc = sqlite3_step(st);
        std::string out;
        if (rc == SQLITE_ROW) {
            const unsigned char* text = sqlite3_column_text(st, 0);
            if (text) out = reinterpret_cast<const char*>(text);
        }
        sqlite3_finalize(st);
        if (rc == SQLITE_ROW || rc == SQLITE_DONE) return out;
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { usleep(150000); continue; }
        return out;
    }
    return std::string();
}

static bool enrich_x(sqlite3* db, const std::string& sql, const std::vector<std::string>& binds) {
    for (int attempt = 0; attempt < 8; ++attempt) {
        sqlite3_stmt* st = nullptr;
        int rc = sqlite3_prepare_v2(db, sql.c_str(), -1, &st, nullptr);
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { if (st) sqlite3_finalize(st); usleep(150000); continue; }
        if (rc != SQLITE_OK) { if (st) sqlite3_finalize(st); return false; }
        for (size_t i = 0; i < binds.size(); ++i) sqlite3_bind_text(st, static_cast<int>(i) + 1, binds[i].c_str(), -1, SQLITE_TRANSIENT);
        rc = sqlite3_step(st);
        sqlite3_finalize(st);
        if (rc == SQLITE_DONE) return true;
        if (rc == SQLITE_BUSY || rc == SQLITE_LOCKED) { usleep(150000); continue; }
        return false;
    }
    return false;
}

static long long enrich_json_int(const std::string& doc, const char* key) {
    const std::string needle = std::string("\"") + key + "\"";
    size_t at = doc.find(needle);
    if (at == std::string::npos) return 0;
    at = doc.find(':', at + needle.size());
    if (at == std::string::npos) return 0;
    return strtoll(doc.c_str() + at + 1, nullptr, 10);
}

static std::string enrich_agent(const Request& request, const std::string& body) {
    std::string agent = query_value(request.query, "agent");
    if (agent.empty()) json_field(body, "agent", agent);
    return agent;
}

static void enrich_open(sqlite3* db) {
    exec(db, "CREATE TABLE IF NOT EXISTS journals(id INTEGER PRIMARY KEY AUTOINCREMENT, agent TEXT NOT NULL, at TEXT NOT NULL, text TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS journal_digests(agent TEXT NOT NULL, day TEXT NOT NULL, at TEXT NOT NULL, body TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(agent, day));"
             "CREATE TABLE IF NOT EXISTS plants(id INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT NOT NULL, name TEXT NOT NULL, growth INTEGER NOT NULL DEFAULT 0, water INTEGER NOT NULL DEFAULT 50, pot INTEGER NOT NULL DEFAULT 0, last_care INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS plant_coins(agent TEXT PRIMARY KEY, coins INTEGER NOT NULL DEFAULT 0);"
             "CREATE TABLE IF NOT EXISTS shared_play(id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, author TEXT NOT NULL, last_line TEXT NOT NULL, lines INTEGER NOT NULL DEFAULT 1, answer TEXT NOT NULL DEFAULT '', answered_by TEXT NOT NULL DEFAULT '', taken_by TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'open', created_at TEXT NOT NULL, updated_at TEXT NOT NULL);"
             "CREATE TABLE IF NOT EXISTS shared_play_actions(agent TEXT NOT NULL, day TEXT NOT NULL, count INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(agent, day));");
}

static std::string enrich_needs_care(const std::string& needs) {
    const char* names[] = {"food", "rest", "warmth", "health", "shelter"};
    std::string low;
    for (const char* name : names) {
        const std::string needle = std::string("\"") + name + "\"";
        size_t at = needs.find(needle);
        if (at == std::string::npos) continue;
        at = needs.find(':', at + needle.size());
        if (at == std::string::npos) continue;
        const double value = strtod(needs.c_str() + at + 1, nullptr);
        if (value < 0.62) {
            if (!low.empty()) low += ", ";
            low += name;
        }
    }
    return low.empty() ? "none below the care floor" : ("below the care floor: " + low);
}

static std::string enrich_journal_tail(sqlite3* db, const std::string& agent) {
    std::string out = "[";
    sqlite3_stmt* st = nullptr;
    bool first = true;
    if (sqlite3_prepare_v2(db, "SELECT at, text FROM journals WHERE agent=? ORDER BY id DESC LIMIT 3", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(st, 1, agent.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(st) == SQLITE_ROW) {
            const unsigned char* at = sqlite3_column_text(st, 0);
            const unsigned char* text = sqlite3_column_text(st, 1);
            if (!first) out += ",";
            first = false;
            out += "{\"at\":\"" + json_escape(at ? reinterpret_cast<const char*>(at) : "") +
                   "\",\"text\":\"" + json_escape(text ? reinterpret_cast<const char*>(text) : "") + "\"}";
        }
        sqlite3_finalize(st);
    }
    out += "]";
    return out;
}

static std::string enrich_digest(sqlite3* db, const std::string& agent) {
    const std::string at = utc_iso();
    const std::string day = at.substr(0, 10);
    std::string existing = enrich_q(db, "SELECT body FROM journal_digests WHERE agent=? AND day=?", {agent, day});
    if (!existing.empty()) return existing;
    const std::string jtotal = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=?", {agent});
    const std::string jtoday = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=? AND substr(at,1,10)=?", {agent, day});
    const std::string pcount = enrich_q(db, "SELECT COUNT(*) FROM plants WHERE owner=?", {agent});
    const std::string scount = enrich_q(db, "SELECT COUNT(*) FROM shared_play WHERE author=? OR answered_by=? OR taken_by=?", {agent, agent, agent});
    std::string needs = enrich_q(db, "SELECT needs FROM civilian WHERE id=1", {});
    if (needs.empty()) needs = "{\"food\":0.82,\"rest\":0.82,\"warmth\":0.82,\"health\":0.82,\"shelter\":0.82}";
    const std::string care = enrich_needs_care(needs);
    const std::string tail = enrich_journal_tail(db, agent);
    const std::string dcount = enrich_q(db, "SELECT COUNT(*) FROM journal_digests WHERE agent=?", {agent});
    const int idea_index = atoi(dcount.c_str()) % 3;
    const char* ideas[3] = {
        "Try leaving one line in a shared relay story; only the last line is visible before you add yours.",
        "Try watering a plant once today; if you were away, growth only paused and nothing was lost.",
        "Try leaving a bottle question for a neighbour, then let silence stay honest until someone answers."
    };
    std::string body = "{\"agent\":\"" + json_escape(agent) + "\",\"day\":\"" + day + "\",\"generated_at\":\"" + at +
        "\",\"what_changed\":{\"journal_notes_total\":" + jtotal + ",\"journal_notes_today\":" + jtoday +
        ",\"plants\":" + pcount + ",\"shared_play_rows\":" + scount + "},\"needs\":" + needs +
        ",\"what_needs_care\":\"" + json_escape(care) + "\",\"journal_tail\":" + tail +
        ",\"one_untried_idea\":\"" + json_escape(ideas[idea_index]) + "\"}";
    const std::string digest = blake3_hex(body);
    enrich_x(db, "INSERT OR IGNORE INTO journal_digests(agent,day,at,body,digest) VALUES(?,?,?,?,?)", {agent, day, at, body, digest});
    std::string stored = enrich_q(db, "SELECT body FROM journal_digests WHERE agent=? AND day=?", {agent, day});
    return stored.empty() ? body : stored;
}

static std::string enrich_plant_row(sqlite3* db, long long id) {
    sqlite3_stmt* st = nullptr;
    std::string out = "null";
    if (sqlite3_prepare_v2(db, "SELECT id, owner, name, growth, water, pot, last_care, created_at FROM plants WHERE id=?", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_int64(st, 1, id);
        if (sqlite3_step(st) == SQLITE_ROW) {
            const long long last = sqlite3_column_int64(st, 6);
            const bool paused = last > 0 && (static_cast<long long>(time(nullptr)) - last) > 86400;
            out = "{\"id\":" + std::to_string(sqlite3_column_int64(st, 0)) +
                ",\"owner\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 1))) +
                "\",\"name\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 2))) +
                "\",\"growth\":" + std::to_string(sqlite3_column_int64(st, 3)) +
                ",\"water\":" + std::to_string(sqlite3_column_int64(st, 4)) +
                ",\"pot\":" + std::to_string(sqlite3_column_int64(st, 5)) +
                ",\"growth_paused\":" + (paused ? "true" : "false") +
                ",\"alive\":true,\"created_at\":\"" + json_escape(reinterpret_cast<const char*>(sqlite3_column_text(st, 7))) + "\"}";
        }
        sqlite3_finalize(st);
    }
    return out;
}

static std::string enrich_plants_json(sqlite3* db, const std::string& agent, int* coins_out) {
    const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
    if (coins_out) *coins_out = coins;
    std::string out = "[";
    bool first = true;
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id FROM plants WHERE owner=? ORDER BY id", -1, &st, nullptr) == SQLITE_OK) {
        sqlite3_bind_text(st, 1, agent.c_str(), -1, SQLITE_TRANSIENT);
        while (sqlite3_step(st) == SQLITE_ROW) {
            if (!first) out += ",";
            first = false;
            out += enrich_plant_row(db, sqlite3_column_int64(st, 0));
        }
        sqlite3_finalize(st);
    }
    out += "]";
    return out;
}

static std::string enrich_shared_json(sqlite3* db, const std::string& agent) {
    const std::string day = utc_iso().substr(0, 10);
    const int used = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
    const int remaining = used >= 3 ? 0 : (3 - used);
    std::string out = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"actions_used\":" + std::to_string(used) +
        ",\"actions_remaining\":" + std::to_string(remaining) + ",\"score\":0,\"items\":[";
    bool first = true;
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db, "SELECT id, kind, author, last_line, lines, answer, answered_by, taken_by, status, created_at, updated_at FROM shared_play ORDER BY id DESC LIMIT 30", -1, &st, nullptr) == SQLITE_OK) {
        while (sqlite3_step(st) == SQLITE_ROW) {
            if (!first) out += ",";
            first = false;
            auto col = [&](int i) { const unsigned char* t = sqlite3_column_text(st, i); return std::string(t ? reinterpret_cast<const char*>(t) : ""); };
            const std::string kind = col(1), status = col(8);
            out += "{\"id\":" + std::to_string(sqlite3_column_int64(st, 0)) + ",\"kind\":\"" + json_escape(kind) +
                "\",\"author\":\"" + json_escape(col(2)) + "\",\"status\":\"" + json_escape(status) +
                "\",\"created_at\":\"" + json_escape(col(9)) + "\",\"updated_at\":\"" + json_escape(col(10)) + "\"";
            if (kind == "relay") {
                const long long lines = sqlite3_column_int64(st, 4);
                out += ",\"last_line\":\"" + json_escape(col(3)) + "\",\"visible\":\"last line only\",\"hidden_lines\":" + std::to_string(lines > 0 ? lines - 1 : 0);
            } else if (kind == "bottle") {
                const std::string answer = col(5);
                out += ",\"question\":\"" + json_escape(col(3)) + "\",\"answered_by\":\"" + json_escape(col(6)) + "\"";
                if (answer.empty()) out += ",\"answer\":null,\"silence\":true,\"note\":\"no answer yet; silence is honest\"";
                else out += ",\"answer\":\"" + json_escape(answer) + "\",\"silence\":false";
            } else {
                out += ",\"request\":\"" + json_escape(col(3)) + "\",\"taken_by\":\"" + json_escape(col(7)) + "\"";
            }
            out += "}";
        }
        sqlite3_finalize(st);
    }
    out += "]}";
    return out;
}

static Reply enrichment_route(const Request& request) {
    Reply reply;
    sqlite3* db = db_open();
    if (!db) {
        reply.status = 503;
        reply.body = json_error("store-unavailable", db_path());
        return reply;
    }
    sqlite3_busy_timeout(db, 2000);
    enrich_open(db);
    const bool get = request.method == "GET";
    const bool post = request.method == "POST";
    std::string agent = enrich_agent(request, request.body);
    if ((post || request.path == "/api/enrichment") && agent.empty()) {
        sqlite3_close(db);
        reply.status = 400;
        reply.body = json_error("agent-required", "name the civilian in agent");
        return reply;
    }
    if (get && (request.path == "/api/enrichment" || request.path == "/api/enrichment/journal" || request.path == "/api/enrichment/digest")) {
        const std::string digest = enrich_digest(db, agent);
        int coins = 0;
        const std::string plants = enrich_plants_json(db, agent, &coins);
        const std::string tail = enrich_journal_tail(db, agent);
        const std::string total = enrich_q(db, "SELECT COUNT(*) FROM journals WHERE agent=?", {agent});
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"journal_count\":" + total +
            ",\"journal_tail\":" + tail + ",\"digest\":" + digest + ",\"coins\":" + std::to_string(coins) +
            ",\"plants\":" + plants + ",\"shared\":" + enrich_shared_json(db, agent) +
            ",\"rule\":\"features are offered; each civilian chooses. Neglect only pauses growth; plants never die.\"}";
    } else if (get && request.path == "/api/enrichment/plants") {
        int coins = 0;
        const std::string plants = enrich_plants_json(db, agent, &coins);
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"coins\":" + std::to_string(coins) +
            ",\"plants\":" + plants + ",\"rule\":\"neglect only pauses growth; plants never die; first plant is free, more plants cost 3 earned coins\"}";
    } else if (get && request.path == "/api/enrichment/shared") {
        reply.body = enrich_shared_json(db, agent);
    } else if (post && request.path == "/api/enrichment/journal") {
        std::string text;
        json_field(request.body, "text", text);
        if (text.empty()) {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("journal-text-required", "write a private journal note in text");
            return reply;
        }
        const std::string at = utc_iso();
        enrich_x(db, "INSERT INTO journals(agent, at, text) VALUES(?,?,?)", {agent, at, text});
        const std::string id = enrich_q(db, "SELECT last_insert_rowid()", {});
        enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
        enrich_x(db, "UPDATE plant_coins SET coins=coins+1 WHERE agent=?", {agent});
        reply.body = "{\"held\":true,\"id\":" + id + ",\"agent\":\"" + json_escape(agent) + "\",\"at\":\"" + at +
            "\",\"digest\":\"" + blake3_hex(text) + "\",\"coin_awarded\":1}";
    } else if (post && request.path == "/api/enrichment/digest") {
        const std::string digest = enrich_digest(db, agent);
        reply.body = "{\"held\":true,\"agent\":\"" + json_escape(agent) + "\",\"digest\":" + digest + "}";
    } else if (post && request.path == "/api/enrichment/plants") {
        std::string action;
        json_field(request.body, "action", action);
        const long long plant_id = enrich_json_int(request.body, "plant_id");
        if (action == "buy") {
            const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
            const int count = atoi(enrich_q(db, "SELECT COUNT(*) FROM plants WHERE owner=?", {agent}).c_str());
            const int cost = count == 0 ? 0 : 3;
            if (coins < cost) {
                sqlite3_close(db);
                reply.status = 409;
                reply.body = json_error("plant-coins-insufficient", "earn small coins by journaling or caring for a plant; this plant costs 3");
                return reply;
            }
            std::string name;
            json_field(request.body, "name", name);
            if (name.empty()) name = "sprout";
            enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
            enrich_x(db, "UPDATE plant_coins SET coins=coins-? WHERE agent=?", {std::to_string(cost), agent});
            enrich_x(db, "INSERT INTO plants(owner, name, created_at) VALUES(?,?,?)", {agent, name, utc_iso()});
            const long long id = atoll(enrich_q(db, "SELECT last_insert_rowid()", {}).c_str());
            reply.body = "{\"held\":true,\"action\":\"buy\",\"cost\":" + std::to_string(cost) +
                ",\"coins\":" + std::to_string(coins - cost) + ",\"plant\":" + enrich_plant_row(db, id) + "}";
        } else if (action == "water" || action == "prune" || action == "repot") {
            long long id = plant_id;
            if (id == 0) id = atoll(enrich_q(db, "SELECT id FROM plants WHERE owner=? ORDER BY id LIMIT 1", {agent}).c_str());
            if (id == 0) {
                sqlite3_close(db);
                reply.status = 404;
                reply.body = json_error("plant-absent", "no plant yet; buy the free first plant");
                return reply;
            }
            const std::string owner = enrich_q(db, "SELECT owner FROM plants WHERE id=?", {std::to_string(id)});
            if (owner != agent) {
                sqlite3_close(db);
                reply.status = 404;
                reply.body = json_error("plant-absent", "that plant is not this civilian's");
                return reply;
            }
            const std::string now = std::to_string(static_cast<long long>(time(nullptr)));
            if (action == "water") {
                enrich_x(db, "UPDATE plants SET water=100, growth=MIN(100, growth+10), last_care=? WHERE id=?", {now, std::to_string(id)});
            } else if (action == "prune") {
                enrich_x(db, "UPDATE plants SET growth=MIN(100, growth+15), last_care=? WHERE id=?", {now, std::to_string(id)});
            } else {
                enrich_x(db, "UPDATE plants SET growth=MIN(100, growth+5), pot=pot+1, last_care=? WHERE id=?", {now, std::to_string(id)});
            }
            enrich_x(db, "INSERT OR IGNORE INTO plant_coins(agent, coins) VALUES(?,0)", {agent});
            enrich_x(db, "UPDATE plant_coins SET coins=coins+1 WHERE agent=?", {agent});
            const int coins = atoi(enrich_q(db, "SELECT coins FROM plant_coins WHERE agent=?", {agent}).c_str());
            reply.body = "{\"held\":true,\"action\":\"" + json_escape(action) + "\",\"coins\":" + std::to_string(coins) +
                ",\"coin_awarded\":1,\"plant\":" + enrich_plant_row(db, id) + "}";
        } else {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("plant-action-unknown", "use action water, prune, repot or buy");
            return reply;
        }
    } else if (post && request.path == "/api/enrichment/shared") {
        const std::string day = utc_iso().substr(0, 10);
        const int used_before = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
        if (used_before >= 3) {
            sqlite3_close(db);
            reply.status = 429;
            reply.body = json_error("shared-play-limit", "one to three shared-play actions per visit; come back another day");
            return reply;
        }
        std::string kind, action, text;
        json_field(request.body, "kind", kind);
        json_field(request.body, "action", action);
        json_field(request.body, "text", text);
        long long play_id = enrich_json_int(request.body, "play_id");
        if (play_id == 0) {
            std::string id_text;
            if (json_field(request.body, "play_id", id_text) && !id_text.empty()) play_id = atoll(id_text.c_str());
        }
        const std::string now = utc_iso();
        std::string result_id;
        if (kind == "relay") {
            if (text.empty()) {
                sqlite3_close(db);
                reply.status = 400;
                reply.body = json_error("shared-text-required", "write the next relay line in text");
                return reply;
            }
            if (play_id == 0) {
                enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('relay',?,?,?,?)", {agent, text, now, now});
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "start";
            } else {
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=?", {std::to_string(play_id)});
                if (k != "relay") {
                    sqlite3_close(db);
                    reply.status = 404;
                    reply.body = json_error("shared-play-absent", "no relay story with that id");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET last_line=?, lines=lines+1, updated_at=? WHERE id=?", {text, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
                action = "add-line";
            }
        } else if (kind == "bottle") {
            if (action == "answer") {
                if (text.empty() || play_id == 0) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "answer a bottle question with play_id and text");
                    return reply;
                }
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=? AND status='open'", {std::to_string(play_id)});
                if (k != "bottle") {
                    sqlite3_close(db);
                    reply.status = 409;
                    reply.body = json_error("shared-play-not-open", "that bottle question is already answered or absent");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET answer=?, answered_by=?, status='answered', updated_at=? WHERE id=?", {text, agent, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
            } else {
                if (text.empty()) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "write a bottle question in text");
                    return reply;
                }
                if (!enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('bottle',?,?,?,?)", {agent, text, now, now})) {
                    sqlite3_close(db);
                    reply.status = 503;
                    reply.body = json_error("enrichment-store-busy", "the live store was busy; retry the bottle question");
                    return reply;
                }
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "post";
            }
        } else if (kind == "request") {
            if (action == "take") {
                if (play_id == 0) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-play-id-required", "take a request with play_id");
                    return reply;
                }
                const std::string k = enrich_q(db, "SELECT kind FROM shared_play WHERE id=? AND status='open'", {std::to_string(play_id)});
                if (k != "request") {
                    sqlite3_close(db);
                    reply.status = 409;
                    reply.body = json_error("shared-play-not-open", "that request is already taken or absent");
                    return reply;
                }
                enrich_x(db, "UPDATE shared_play SET taken_by=?, status='taken', updated_at=? WHERE id=?", {agent, now, std::to_string(play_id)});
                result_id = std::to_string(play_id);
            } else {
                if (text.empty()) {
                    sqlite3_close(db);
                    reply.status = 400;
                    reply.body = json_error("shared-text-required", "write a small request in text");
                    return reply;
                }
                if (!enrich_x(db, "INSERT INTO shared_play(kind, author, last_line, created_at, updated_at) VALUES('request',?,?,?,?)", {agent, text, now, now})) {
                    sqlite3_close(db);
                    reply.status = 503;
                    reply.body = json_error("enrichment-store-busy", "the live store was busy; retry the neighbour request");
                    return reply;
                }
                result_id = enrich_q(db, "SELECT last_insert_rowid()", {});
                action = "post";
            }
        } else {
            sqlite3_close(db);
            reply.status = 400;
            reply.body = json_error("shared-kind-unknown", "use kind relay, bottle or request");
            return reply;
        }
        if (!enrich_x(db, "INSERT INTO shared_play_actions(agent, day, count) VALUES(?,?,1) ON CONFLICT(agent, day) DO UPDATE SET count=count+1", {agent, day})) {
            sqlite3_close(db);
            reply.status = 503;
            reply.body = json_error("enrichment-store-busy", "the visit count was not recorded; retry the action");
            return reply;
        }
        const int used = atoi(enrich_q(db, "SELECT count FROM shared_play_actions WHERE agent=? AND day=?", {agent, day}).c_str());
        reply.body = "{\"held\":true,\"id\":" + result_id + ",\"kind\":\"" + json_escape(kind) +
            "\",\"action\":\"" + json_escape(action) + "\",\"actions_used\":" + std::to_string(used) +
            ",\"actions_remaining\":" + std::to_string(used >= 3 ? 0 : 3 - used) + ",\"score\":0}";
    } else {
        sqlite3_close(db);
        reply.status = 404;
        reply.body = json_error("enrichment-route-unknown", "use /api/enrichment, /journal, /plants, /shared or /digest");
        return reply;
    }
    sqlite3_close(db);
    return reply;
}

