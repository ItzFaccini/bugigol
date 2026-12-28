package com.itzfaccini.housefc;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

/** Troca linhas de texto entre dois celulares na mesma rede. Não sabe nada do jogo nem do Android, para dar para testar no computador. */
class Fio {

    static final int PORTA = 47653;
    private static final String PERGUNTA = "HOUSEFC?1";
    private static final String RESPOSTA = "HOUSEFC!1 ";
    private static final int MAX = 1 << 20;

    interface Ouvinte {
        void linha(int de, String texto);

        void caiu(int de);
    }

    /** Prende a conexão ao Wi-Fi, para o Android não tentar pelos dados móveis. */
    interface Preparo {
        void socket(Socket s) throws IOException;

        void datagrama(DatagramSocket s) throws IOException;
    }

    private static class Ponta {

        final Socket s;
        final ExecutorService saida = Executors.newSingleThreadExecutor();

        Ponta(Socket s) {
            this.s = s;
        }
    }

    private final Ouvinte ouvinte;
    private final Map<Integer, Ponta> pontas = new ConcurrentHashMap<>();
    private final AtomicInteger conta = new AtomicInteger();
    private ServerSocket servidor;
    private DatagramSocket anuncio;
    private volatile String cartaz = "";

    Fio(Ouvinte o) {
        ouvinte = o;
    }

    /** Abre a sala neste celular. O cartaz é o que os outros recebem ao procurar salas; vazio não aparece na lista. */
    synchronized void abrir(String texto) throws IOException {
        cartaz = texto;
        if (servidor != null && !servidor.isClosed()) return;
        ServerSocket s = new ServerSocket();
        s.setReuseAddress(true);
        try {
            s.bind(new InetSocketAddress(PORTA), 4);
        } catch (IOException e) {
            s.close();
            throw e;
        }
        servidor = s;
        fundo(() -> {
            while (!s.isClosed()) {
                try {
                    Socket c = s.accept();
                    if (pontas.size() >= 6) c.close();
                    else ligar(c);
                } catch (IOException e) {
                    if (!s.isClosed()) dorme(200);
                }
            }
        });
        try {
            DatagramSocket d = new DatagramSocket(null);
            d.setReuseAddress(true);
            d.bind(new InetSocketAddress(PORTA));
            anuncio = d;
            fundo(() -> responde(d));
        } catch (IOException e) {
            anuncio = null; // sem anúncio ainda dá para entrar pelo código
        }
    }

    private void responde(DatagramSocket d) {
        byte[] b = new byte[256];
        while (!d.isClosed()) {
            try {
                DatagramPacket p = new DatagramPacket(b, b.length);
                d.receive(p);
                String c = cartaz;
                if (c.isEmpty() || !PERGUNTA.equals(new String(b, 0, p.getLength(), StandardCharsets.UTF_8))) continue;
                byte[] r = (RESPOSTA + c).getBytes(StandardCharsets.UTF_8);
                d.send(new DatagramPacket(r, r.length, p.getSocketAddress()));
            } catch (IOException e) {
                if (!d.isClosed()) dorme(200);
            }
        }
    }

    /** Pergunta para a rede toda quem tem sala aberta. Devolve endereço e cartaz de cada uma. */
    static Map<String, String> procurar(List<InetAddress> alvos, Preparo preparo, int ms) {
        Map<String, String> achadas = new LinkedHashMap<>();
        try (DatagramSocket d = new DatagramSocket()) {
            try {
                preparo.datagrama(d);
            } catch (IOException e) {
                // segue sem prender ao Wi-Fi
            }
            d.setBroadcast(true);
            byte[] q = PERGUNTA.getBytes(StandardCharsets.UTF_8), b = new byte[512];
            long ate = System.currentTimeMillis() + ms, outra = 0;
            while (System.currentTimeMillis() < ate) {
                if (System.currentTimeMillis() >= outra) {
                    outra = System.currentTimeMillis() + 500; // pacotes assim se perdem: pergunta mais de uma vez
                    for (InetAddress a : alvos) {
                        try {
                            d.send(new DatagramPacket(q, q.length, a, PORTA));
                        } catch (IOException e) {
                            // esta rede não aceita; tenta as outras
                        }
                    }
                }
                try {
                    d.setSoTimeout(200);
                    DatagramPacket p = new DatagramPacket(b, b.length);
                    d.receive(p);
                    String t = new String(b, 0, p.getLength(), StandardCharsets.UTF_8);
                    if (t.startsWith(RESPOSTA)) achadas.put(p.getAddress().getHostAddress(), t.substring(RESPOSTA.length()));
                } catch (SocketTimeoutException e) {
                    // ninguém respondeu ainda
                }
            }
        } catch (IOException e) {
            // sem rede: lista vazia
        }
        return achadas;
    }

    int chamar(String ip, Preparo preparo, int ms) throws IOException {
        Socket s = new Socket();
        try {
            if (preparo != null) preparo.socket(s);
            s.connect(new InetSocketAddress(ip, PORTA), ms);
        } catch (IOException e) {
            s.close();
            throw e;
        }
        return ligar(s);
    }

    private int ligar(Socket s) throws IOException {
        s.setTcpNoDelay(true);
        int id = conta.incrementAndGet();
        pontas.put(id, new Ponta(s));
        fundo(() -> {
            try (InputStream e = new BufferedInputStream(s.getInputStream())) {
                ByteArrayOutputStream l = new ByteArrayOutputStream();
                int c;
                while ((c = e.read()) >= 0) {
                    if (c == '\n') {
                        ouvinte.linha(id, new String(l.toByteArray(), StandardCharsets.UTF_8));
                        l.reset();
                    } else {
                        l.write(c);
                        if (l.size() > MAX) break;
                    }
                }
            } catch (IOException e) {
                // caiu
            }
            desligar(id);
            ouvinte.caiu(id);
        });
        return id;
    }

    void mandar(int id, String texto) {
        Ponta p = pontas.get(id);
        if (p == null) return;
        byte[] b = (texto + "\n").getBytes(StandardCharsets.UTF_8);
        try {
            p.saida.execute(() -> {
                try {
                    p.s.getOutputStream().write(b);
                    p.s.getOutputStream().flush();
                } catch (IOException e) {
                    fecha(p.s);
                }
            });
        } catch (java.util.concurrent.RejectedExecutionException e) {
            // já estava desligando
        }
    }

    /** Desliga depois de mandar o que já estava na fila. */
    void desligar(int id) {
        Ponta p = pontas.remove(id);
        if (p == null) return;
        p.saida.execute(() -> fecha(p.s));
        p.saida.shutdown();
    }

    synchronized void fechar() {
        cartaz = "";
        if (servidor != null) fecha(servidor);
        if (anuncio != null) anuncio.close();
        servidor = null;
        anuncio = null;
        for (int id : new ArrayList<>(pontas.keySet())) desligar(id);
    }

    private static void fecha(java.io.Closeable c) {
        try {
            c.close();
        } catch (IOException e) {
            // tanto faz
        }
    }

    private static void fundo(Runnable r) {
        Thread t = new Thread(r, "house-fc-wifi");
        t.setDaemon(true);
        t.start();
    }

    private static void dorme(int ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
