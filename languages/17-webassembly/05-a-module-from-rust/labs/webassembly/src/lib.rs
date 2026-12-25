use wasm_bindgen::prelude::*;

/// The thank you, with the name in capitals.
#[wasm_bindgen]
pub fn thanks(name: &str) -> String {
    format!("Thank you, {}", name.to_uppercase())
}

/// What an order such as "2x1500 1x800" costs.
#[wasm_bindgen]
pub fn total(order: &str) -> Result<u32, JsError> {
    let mut sum: u32 = 0;
    for line in order.split_whitespace() {
        let cost = cost_of(line).ok_or_else(|| JsError::new(&format!("I can't read {line}")))?;
        sum = sum.checked_add(cost).ok_or_else(|| JsError::new("this bill is too big"))?;
    }
    Ok(sum)
}

/// "2x1500" is 3000. Anything we can't read, or too big for a u32, is None.
fn cost_of(line: &str) -> Option<u32> {
    let (count, price) = line.split_once('x')?;
    let count: u32 = count.parse().ok()?;
    let price: u32 = price.parse().ok()?;
    count.checked_mul(price)
}
