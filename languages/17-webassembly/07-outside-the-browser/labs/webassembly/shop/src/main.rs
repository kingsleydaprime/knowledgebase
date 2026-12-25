use std::{env, fs, process::exit};

fn main() {
    let Some(path) = env::args().nth(1) else {
        stop("which file? For example: orders/monday.txt");
    };
    let text = fs::read_to_string(&path)
        .unwrap_or_else(|problem| stop(&format!("I can't open {path}: {problem}")));

    let mut day: u64 = 0;
    for order in text.lines() {
        let cost = total(order).unwrap_or_else(|| stop(&format!("I can't read this order: {order}")));
        println!("{order}: ₦{cost}");
        day += cost;
    }
    println!("The whole day: ₦{day}");
}

/// Say what's wrong, and end with the number 1, which means "it didn't work".
fn stop(problem: &str) -> ! {
    eprintln!("{problem}");
    exit(1)
}

/// "2x1500 1x800" is 3800. Anything we can't read is None.
fn total(order: &str) -> Option<u64> {
    let mut sum = 0;
    for line in order.split_whitespace() {
        let (count, price) = line.split_once('x')?;
        let count: u32 = count.parse().ok()?;
        let price: u32 = price.parse().ok()?;
        sum += u64::from(count) * u64::from(price);
    }
    Some(sum)
}
