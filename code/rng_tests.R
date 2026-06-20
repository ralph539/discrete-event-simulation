# 6-test randomness battery for the Park-Miller MINSTD LCG.

if (!require("randtoolbox")) install.packages("randtoolbox", repos = "https://cloud.r-project.org")
library(randtoolbox)

# MINSTD parameters
m    <- 2^31 - 1
a    <- 48271
c    <- 0
seed <- 42

generate_lcg <- function(n, seed, m, a, c) {
  out <- numeric(n); cur <- seed
  if (cur == 0 && c == 0) cur <- 1
  for (i in seq_len(n)) {
    cur    <- (a * cur + c) %% m
    out[i] <- cur / m
  }
  out
}

x <- generate_lcg(10000, seed, m, a, c)

report <- function(res, name) {
  p <- tryCatch(res$p.value, error = function(e) NA)
  cat(sprintf("\n--- %s ---\n", name)); print(res)
  if (is.na(p)) cat("  (no p-value)\n")
  else if (p < 0.05) cat(sprintf("  REJECT randomness (p = %.4g)\n", p))
  else               cat(sprintf("  Cannot reject randomness (p = %.4g)\n", p))
}

report(gap.test(x),           "1. Gap test")
report(freq.test(x),          "2. Frequency (monobit)")
report(serial.test(x, d = 2), "3. Serial (pairs)")
report(poker.test(x),         "4. Poker")
report(order.test(x, d = 4),  "5. Order")
report(ks.test(x, "punif"),   "6. Kolmogorov-Smirnov")

pdf("rng_diagnostics.pdf", width = 7, height = 4)
par(mfrow = c(1, 2))
hist(x, breaks = 20, main = "LCG output histogram", xlab = "u")
plot(x[-length(x)], x[-1], pch = ".", main = "(X_n, X_{n+1}) lattice",
     xlab = expression(X[n]), ylab = expression(X[n+1]))
dev.off()
cat("\nWrote rng_diagnostics.pdf\n")
