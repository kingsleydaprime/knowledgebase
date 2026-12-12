import type { Request, Response, NextFunction } from "express";

export function kitchenOnly(req: Request, res: Response, next: NextFunction) {
  if (req.header("X-Staff-Key") !== "jollof123") {
    res.status(401).json({ error: "Kitchen staff only" });
    return;
  }
  next();
}
