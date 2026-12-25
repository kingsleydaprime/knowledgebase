(module
  ;; The price of some plates. Ten plates or more: 500 naira off.
  (func (export "total") (param $price i32) (param $plates i32) (result i32)
    (local $sum i32)

    local.get $price
    local.get $plates
    i32.mul
    local.set $sum

    local.get $plates
    i32.const 10
    i32.ge_s
    if
      local.get $sum
      i32.const 500
      i32.sub
      local.set $sum
    end

    local.get $sum)

  ;; Friends share a bill: what each one pays, and what is left over.
  (func (export "each") (param $sum i32) (param $people i32) (result i32)
    local.get $sum
    local.get $people
    i32.div_s)

  (func (export "left") (param $sum i32) (param $people i32) (result i32)
    local.get $sum
    local.get $people
    i32.rem_s)

  ;; Put away $step on day 1, twice that on day 2, and so on.
  ;; On which day do you have $goal?
  (func (export "days") (param $goal i32) (param $step i32) (result i32)
    (local $day i32)
    (local $saved i32)

    loop $again
      local.get $day
      i32.const 1
      i32.add
      local.set $day

      local.get $saved
      local.get $day
      local.get $step
      i32.mul
      i32.add
      local.set $saved

      local.get $saved
      local.get $goal
      i32.lt_s
      br_if $again
    end

    local.get $day))
