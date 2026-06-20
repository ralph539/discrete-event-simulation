# ANOVA + interaction analysis on doe_results.csv.
# Outputs: doe_anova.txt, doe_plots.pdf, optimum cell.

if (!file.exists("doe_results.csv")) {
  stop("Run  python3 run_doe.py  first.")
}

d <- read.csv("doe_results.csv")
d$lambda <- factor(d$lambda)
d$mu     <- factor(d$mu)
d$c      <- factor(d$c)

cat("Design summary\n", strrep("-", 40), "\n", sep = "")
print(table(d$lambda, d$mu, d$c))

# Boxplots
pdf("doe_plots.pdf", width = 9, height = 7)
op <- par(mfrow = c(2, 2), mar = c(4, 4, 3, 1))
boxplot(Wq ~ lambda, data = d, xlab = "lambda", ylab = "Wq", main = "Wq by lambda")
boxplot(Wq ~ mu,     data = d, xlab = "mu",     ylab = "Wq", main = "Wq by mu")
boxplot(Wq ~ c,      data = d, xlab = "c",      ylab = "Wq", main = "Wq by c")
boxplot(Wq ~ interaction(lambda, c), data = d,
        xlab = "lambda x c", ylab = "Wq", las = 2, main = "Wq by (lambda, c)")

# Three-way ANOVA + Tukey
fit <- aov(Wq ~ lambda * mu * c, data = d)
sink("doe_anova.txt")
cat("=== Three-way ANOVA on Wq ===\n\n"); print(summary(fit))
cat("\n=== Tukey HSD ===\n");             print(TukeyHSD(fit, which = c("lambda","mu","c")))
sink()

# Interaction plots
par(mfrow = c(2, 2))
with(d, interaction.plot(lambda, c,  Wq, type="b", legend=TRUE, ylab="mean Wq", main="lambda x c"))
with(d, interaction.plot(mu,     c,  Wq, type="b", legend=TRUE, ylab="mean Wq", main="mu x c"))
with(d, interaction.plot(lambda, mu, Wq, type="b", legend=TRUE, ylab="mean Wq", main="lambda x mu"))

# Residual diagnostics
plot(fit, which = 1, main = "Residuals vs fitted")
plot(fit, which = 2, main = "Q-Q of residuals")
par(op)
dev.off()

# Optimum cell under rho >= 0.5
agg <- aggregate(cbind(Wq, rho) ~ lambda + mu + c, data = d, FUN = mean)
best <- subset(agg, rho >= 0.50)
best <- best[which.min(best$Wq), ]
cat("\n--- Optimum (min Wq | rho >= 0.5) ---\n"); print(best)
cat("\nWrote doe_anova.txt and doe_plots.pdf\n")
