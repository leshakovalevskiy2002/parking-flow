local now = tonumber(redis.call('TIME')[1])
local old_exp = tonumber(ARGV[1])

local revoked_family = KEYS[3]
if redis.call('EXISTS', revoked_family) == 1 then
    if redis.call('GET', revoked_family) == ARGV[6] then
        return {'revoked', '0'}
    end
    return {'compromised', '0'}
end

local revoked_old = KEYS[1]
if redis.call('EXISTS', revoked_old) == 1 then
    local members = redis.call('HGETALL', KEYS[2])
    local max_ttl = old_exp - now
    if max_ttl < 1 then max_ttl = 1 end
    for i = 1, #members, 2 do
        local member = members[i]
        local exp = tonumber(members[i + 1])
        local ttl = exp - now
        if ttl < 1 then ttl = 1 end
        if ttl > max_ttl then max_ttl = ttl end
        redis.call('SET', ARGV[4] .. member, '1', 'EX', ttl)
    end
    redis.call('SET', revoked_family, ARGV[5], 'EX', max_ttl)
    redis.call('DEL', KEYS[2])
    return {'compromised', tostring(math.floor(#members / 2))}
end

local old_ttl = old_exp - now
if old_ttl < 1 then old_ttl = 1 end
local new_ttl = tonumber(ARGV[3]) - now
if new_ttl < 1 then new_ttl = 1 end

redis.call('SET', revoked_old, '1', 'EX', old_ttl)
redis.call('HSET', KEYS[2], ARGV[2], ARGV[3])
redis.call('EXPIRE', KEYS[2], new_ttl)
return {'ok', '0'}
