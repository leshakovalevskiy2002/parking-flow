local now = tonumber(redis.call('TIME')[1])
local old_exp = tonumber(ARGV[1])

local revoked_family = KEYS[2]
if redis.call('EXISTS', revoked_family) == 1 then
    return {'revoked', '0'}
end

local members = redis.call('HGETALL', KEYS[1])
local max_ttl = old_exp - now
if max_ttl < 1 then max_ttl = 1 end
for i = 1, #members, 2 do
    local member = members[i]
    local exp = tonumber(members[i + 1])
    local ttl = exp - now
    if ttl < 1 then ttl = 1 end
    if ttl > max_ttl then max_ttl = ttl end
    redis.call('SET', ARGV[2] .. member, '1', 'EX', ttl)
end

redis.call('SET', revoked_family, ARGV[4], 'EX', max_ttl)
redis.call('DEL', KEYS[1])
return {'ok', tostring(math.floor(#members / 2))}
