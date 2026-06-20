// Standalone Java M/M/1 simulator with GPSS block semantics.
// Used as the GPSS reference engine for cross-verification.
// Run:  javac GpssMM1.java && java GpssMM1 <warmup> <measure>

import java.util.PriorityQueue;
import java.util.Random;

public class GpssMM1 {

    // ----- Parameters (Kendall M/M/1) ----------------------------------
    static final double LAMBDA = 0.8;          // arrival rate
    static final double MU     = 1.0;          // service rate
    static final int    SERVERS = 1;           // c

    static double clock = 0.0;
    static PriorityQueue<Event> FEL = new PriorityQueue<>();
    static long seq = 0;                       // tie-break for stable order

    // GPSS state -------------------------------------------------------
    static int busy = 0;                       // SEIZE-tracked
    static java.util.ArrayDeque<Customer> line = new java.util.ArrayDeque<>();

    // statistics (time-weighted) ---------------------------------------
    static double areaQ = 0.0;                 // ∫ queue length dt
    static double areaBusy = 0.0;              // ∫ busy dt
    static double lastStatTime = 0.0;
    static double statsStart = 0.0;            // warmup-end clock

    // per-customer stats
    static int finished = 0;
    static int totalQueueEntries = 0;
    static int maxQueueLen = 0;
    static double sumWait = 0.0;
    static double sumSojourn = 0.0;

    static Random arrRng = new Random(11);     // independent streams
    static Random svcRng = new Random(23);

    static int customersToTerminate = 0;
    static long nextCid = 0;

    static class Event implements Comparable<Event> {
        double time; long order; String kind; Customer cust;
        Event(double t, String k, Customer c) {
            this.time = t; this.order = seq++; this.kind = k; this.cust = c;
        }
        public int compareTo(Event other) {
            if (time != other.time) return Double.compare(time, other.time);
            return Long.compare(order, other.order);
        }
    }
    static class Customer {
        long cid; double arrivedAt; double startedAt;
        Customer(long id, double t) { cid = id; arrivedAt = t; }
    }

    // GPSS verbs ------------------------------------------------------
    static double expSample(Random r, double rate) {
        double u = r.nextDouble(); if (u <= 0) u = 1e-12;
        return -Math.log(u) / rate;
    }

    static void GENERATE() { // schedule next external arrival
        double t = clock + expSample(arrRng, LAMBDA);
        FEL.add(new Event(t, "ARRIVE", new Customer(nextCid++, t)));
    }

    static void QUEUE(Customer c)   { line.addLast(c); totalQueueEntries++; if (line.size() > maxQueueLen) maxQueueLen = line.size(); }
    static void DEPART(Customer c)  { /* customer leaves the line (after SEIZE) */ }

    static void SEIZE(Customer c) {
        busy = SERVERS;
        c.startedAt = clock;
        sumWait += clock - c.arrivedAt;
        double svc = expSample(svcRng, MU);
        FEL.add(new Event(clock + svc, "DEPART", c));
    }

    static void RELEASE() { busy = 0; }

    static void TERMINATE(Customer c) {
        sumSojourn += clock - c.arrivedAt;
        finished++;
        customersToTerminate--;
    }

    static void updateAreas(double t) {
        double dt = t - lastStatTime;
        if (dt > 0) { areaQ += line.size() * dt; areaBusy += busy * dt; }
        lastStatTime = t;
    }

    static void onArrival(Event ev) {
        updateAreas(ev.time);
        GENERATE();                       // schedule next arrival
        Customer c = ev.cust;
        if (busy < SERVERS) {
            QUEUE(c); DEPART(c); SEIZE(c);
            line.removeFirstOccurrence(c);
        } else {
            QUEUE(c);                     // wait in line
        }
    }

    static void onDeparture(Event ev) {
        updateAreas(ev.time);
        TERMINATE(ev.cust);
        RELEASE();
        if (!line.isEmpty()) {
            Customer nxt = line.pollFirst();
            DEPART(nxt); SEIZE(nxt);
        }
    }

    static void run(int target) {
        customersToTerminate = target;
        while (customersToTerminate > 0 && !FEL.isEmpty()) {
            Event ev = FEL.poll();
            clock = ev.time;
            switch (ev.kind) {
                case "ARRIVE": onArrival(ev); break;
                case "DEPART": onDeparture(ev); break;
            }
        }
    }

    static void resetStatistics() {
        finished = 0;
        totalQueueEntries = 0;
        maxQueueLen = 0;
        sumWait = 0;
        sumSojourn = 0;
        areaQ = 0;
        areaBusy = 0;
        lastStatTime = clock;
        statsStart = clock;
    }

    public static void main(String[] args) {
        int warmup  = args.length > 0 ? Integer.parseInt(args[0]) : 10_000;
        int measure = args.length > 1 ? Integer.parseInt(args[1]) : 50_000;

        GENERATE();                                   // first arrival
        System.out.println(">>> warm-up: " + warmup + " customers");
        run(warmup);
        System.out.printf("    clock = %.4f%n", clock);

        resetStatistics();                            // RESET analogue

        System.out.println(">>> measurement: " + measure + " customers");
        run(measure);
        System.out.printf("    clock = %.4f%n", clock);

        updateAreas(clock);
        double window = clock - statsStart;

        System.out.println();
        System.out.println("=== Java GPSS-style M/M/1 reference run ===");
        System.out.printf("lambda = %.4f   mu = %.4f   c = %d%n", LAMBDA, MU, SERVERS);
        System.out.printf("Window length          = %.4f%n", window);
        System.out.printf("Customers finished     = %d%n", finished);
        System.out.println();
        System.out.println("FACILITY  TELLER");
        System.out.printf("  utilisation rho      = %.6f%n", areaBusy / window);
        System.out.println();
        System.out.println("QUEUE     LINE");
        System.out.printf("  total entries        = %d%n",   totalQueueEntries);
        System.out.printf("  max content          = %d%n",   maxQueueLen);
        System.out.printf("  mean content   Lq    = %.6f%n", areaQ / window);
        System.out.printf("  mean wait      Wq    = %.6f%n", sumWait / finished);
        System.out.printf("  mean sojourn    W    = %.6f%n", sumSojourn / finished);
    }
}
