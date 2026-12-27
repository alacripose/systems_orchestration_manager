// Builds the Hearth POSIX server staging source from the family Basement Chat POSIX source.
// Output stays inside probes/T-BUFFY-0040/staging/.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const srcPath = 'projects/basement-chat/server/posix/basement_chat_posix.cpp';
let s = readFileSync(srcPath, 'utf8');
const before = s.length;

// Own app identity, certificate names, cookie names and user-facing name.
s = s.split('basement-chat').join('hearth');
s = s.split('Basement').join('Hearth');
s = s.split('basement_session').join('hearth_session');
s = s.split('basement_pending_key').join('hearth_pending_key');

// Health must name tokenrouter-refused when the key file is absent.
const oldHealth = `        reply.body = std::string("{\\"held\\":true,\\"schema\\":\\"") + kIdentitySchema +
                     "\\",\\"transport\\":\\"openssl-tls\\",\\"provider\\":\\"tokenrouter\\","
                     "\\"model\\":\\"" + kModel + "\\",\\"key\\":" +
                     (read_key().empty() ? "false" : "true") + ",\\"chats\\":" +
                     std::to_string(g_chats.load()) + ",\\"agent\\":\\"" + agent_id() +`;
const newHealth = `        const bool key_present = !read_key().empty();
        const std::string key_refusal = key_present ? "null" : "\\"tokenrouter-refused\\"";
        const std::string key_detail = key_present ? "null"
            : ("\\"no TokenRouter key at " + path_escape(key_path()) + "\\"");
        reply.body = std::string("{\\"held\\":true,\\"schema\\":\\"") + kIdentitySchema +
                     "\\",\\"name\\":\\"" + kName +
                     "\\",\\"transport\\":\\"openssl-tls\\",\\"provider\\":\\"tokenrouter\\","
                     "\\"model\\":\\"" + kModel + "\\",\\"key\\":" +
                     (key_present ? "true" : "false") +
                     ",\\"refusal\\":" + key_refusal + ",\\"detail\\":" + key_detail + ",\\"chats\\":" +
                     std::to_string(g_chats.load()) + ",\\"agent\\":\\"" + agent_id() +`;
if (!s.includes(oldHealth)) throw new Error('health snippet not found');

// Invite-only sign-up: only a name listed in data/invites.txt may create an account.
const oldSignup = `static Reply handle_signup_form(const Request& request) {
    sqlite3* db = db_open();`;
const newSignup = `static bool invite_allowed(const std::string& username) {
    std::string text;
    if (!read_file(g_data + "/invites.txt", text)) return false;
    auto lower = [](std::string value) {
        std::transform(value.begin(), value.end(), value.begin(),
                       [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
        return value;
    };
    const std::string wanted = lower(username);
    size_t at = 0;
    while (at <= text.size()) {
        const size_t end = text.find('\\n', at);
        const std::string line = lower(trim(text.substr(at, end == std::string::npos ? std::string::npos : end - at)));
        if (!line.empty() && line == wanted) return true;
        if (end == std::string::npos) break;
        at = end + 1;
    }
    return false;
}

static Reply handle_signup_form(const Request& request) {
    sqlite3* db = db_open();`;
if (!s.includes(oldSignup)) throw new Error('signup start snippet not found');

const oldGate = `        return signup_page(problem, 400);
    }
    const std::string hash = password_hash(password);`;
const newGate = `        return signup_page(problem, 400);
    }
    if (!invite_allowed(username)) {
        sqlite3_exec(db, "ROLLBACK", nullptr, nullptr, nullptr);
        sqlite3_close(db);
        refuse_record("signup-invite-required", "/sign-up");
        return signup_page("invite-required: " + username + " is not invited.", 403);
    }
    const std::string hash = password_hash(password);`;
if (!s.includes(oldGate)) throw new Error('signup gate snippet not found');

s = s.replace(oldHealth, newHealth);
s = s.replace(oldSignup, newSignup);
s = s.replace(oldGate, newGate);

mkdirSync('probes/T-BUFFY-0040/staging', { recursive: true });
writeFileSync('probes/T-BUFFY-0040/staging/hearth_posix.cpp', s);
const leftovers = (s.match(/basement/gi) || []).length;
console.log(JSON.stringify({ before, after: s.length, leftovers, hasHealth: s.includes('tokenrouter-refused'), hasInvite: s.includes('invite-required: ') }));
