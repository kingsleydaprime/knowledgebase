(module
  (memory (export "memory") 1)
  (data (i32.const 0) "Thank you, ")

  ;; Add up $count numbers. The first one is at address $at.
  (func (export "sum") (param $at i32) (param $count i32) (result i32)
    (local $sum i32)
    block $done
      loop $again
        local.get $count
        i32.eqz
        br_if $done

        local.get $sum
        local.get $at
        i32.load
        i32.add
        local.set $sum

        local.get $at
        i32.const 4
        i32.add
        local.set $at

        local.get $count
        i32.const 1
        i32.sub
        local.set $count
        br $again
      end
    end
    local.get $sum)

  ;; Turn a to z into A to Z, in place, for $count bytes from address $at.
  (func (export "capitals") (param $at i32) (param $count i32)
    (local $byte i32)
    block $done
      loop $again
        local.get $count
        i32.eqz
        br_if $done

        local.get $at
        i32.load8_u
        local.set $byte

        local.get $byte
        i32.const 97   ;; a
        i32.ge_u
        local.get $byte
        i32.const 122  ;; z
        i32.le_u
        i32.and
        if
          local.get $at
          local.get $byte
          i32.const 32
          i32.sub
          i32.store8
        end

        local.get $at
        i32.const 1
        i32.add
        local.set $at

        local.get $count
        i32.const 1
        i32.sub
        local.set $count
        br $again
      end
    end))
