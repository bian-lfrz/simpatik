--
-- PostgreSQL database dump
--

\restrict hpU4aefacReTyKIrHdVcZEcu9sly92irZMtao2yuJe1Xr76k41Z7vw6WNi0BZWJ

-- Dumped from database version 17.11 (Debian 17.11-0+deb13u1)
-- Dumped by pg_dump version 17.11 (Debian 17.11-0+deb13u1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: challenge_event; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.challenge_event (
    challenge_id integer NOT NULL,
    judul character varying(150) NOT NULL,
    kategori character varying(50) NOT NULL,
    deskripsi text NOT NULL,
    flags character varying(255) NOT NULL,
    poin integer NOT NULL,
    link_attachment character varying(255) NOT NULL,
    tryout_id integer,
    hint text
);


ALTER TABLE public.challenge_event OWNER TO postgres;

--
-- Name: challenge_event_challenge_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.challenge_event_challenge_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.challenge_event_challenge_id_seq OWNER TO postgres;

--
-- Name: challenge_event_challenge_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.challenge_event_challenge_id_seq OWNED BY public.challenge_event.challenge_id;


--
-- Name: evaluasi_kesiapan; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.evaluasi_kesiapan (
    evaluasi_id integer NOT NULL,
    status_kesiapan character varying(50) NOT NULL,
    catatan_rekomendasi text,
    tanggal_evaluasi timestamp without time zone NOT NULL,
    pengguna_id integer
);


ALTER TABLE public.evaluasi_kesiapan OWNER TO postgres;

--
-- Name: evaluasi_kesiapan_evaluasi_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.evaluasi_kesiapan_evaluasi_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.evaluasi_kesiapan_evaluasi_id_seq OWNER TO postgres;

--
-- Name: evaluasi_kesiapan_evaluasi_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.evaluasi_kesiapan_evaluasi_id_seq OWNED BY public.evaluasi_kesiapan.evaluasi_id;


--
-- Name: modul; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.modul (
    modul_id integer NOT NULL,
    judul character varying(150) NOT NULL,
    link_file character varying(255) NOT NULL,
    deadline timestamp without time zone NOT NULL,
    deskripsi text,
    pelatihan_id integer
);


ALTER TABLE public.modul OWNER TO postgres;

--
-- Name: modul_modul_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.modul_modul_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.modul_modul_id_seq OWNER TO postgres;

--
-- Name: modul_modul_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.modul_modul_id_seq OWNED BY public.modul.modul_id;


--
-- Name: pelatihan; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.pelatihan (
    pelatihan_id integer NOT NULL,
    nama_pelatihan character varying(100) NOT NULL,
    tanggal_waktu timestamp without time zone NOT NULL,
    lokasi character varying(255) NOT NULL,
    deskripsi text
);


ALTER TABLE public.pelatihan OWNER TO postgres;

--
-- Name: pelatihan_pelatihan_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.pelatihan_pelatihan_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.pelatihan_pelatihan_id_seq OWNER TO postgres;

--
-- Name: pelatihan_pelatihan_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.pelatihan_pelatihan_id_seq OWNED BY public.pelatihan.pelatihan_id;


--
-- Name: pendaftaran; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.pendaftaran (
    pendaftaran_id integer NOT NULL,
    tanggal_daftar timestamp without time zone NOT NULL,
    status_pendaftaran character varying(20) NOT NULL,
    pengguna_id integer,
    pelatihan_id integer
);


ALTER TABLE public.pendaftaran OWNER TO postgres;

--
-- Name: pendaftaran_pendaftaran_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.pendaftaran_pendaftaran_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.pendaftaran_pendaftaran_id_seq OWNER TO postgres;

--
-- Name: pendaftaran_pendaftaran_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.pendaftaran_pendaftaran_id_seq OWNED BY public.pendaftaran.pendaftaran_id;


--
-- Name: pengguna; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.pengguna (
    pengguna_id integer NOT NULL,
    username character varying(50) NOT NULL,
    passwords character varying(255) NOT NULL,
    nama_lengkap character varying(100) NOT NULL,
    email character varying(100) NOT NULL,
    status_aktif boolean NOT NULL,
    role_id integer,
    status_kesiapan character varying(50) DEFAULT 'Belum Dievaluasi'::character varying,
    catatan_evaluasi text
);


ALTER TABLE public.pengguna OWNER TO postgres;

--
-- Name: pengguna_pengguna_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.pengguna_pengguna_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.pengguna_pengguna_id_seq OWNER TO postgres;

--
-- Name: pengguna_pengguna_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.pengguna_pengguna_id_seq OWNED BY public.pengguna.pengguna_id;


--
-- Name: pengumpulan; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.pengumpulan (
    pengumpulan_id integer NOT NULL,
    link_jawaban character varying(255) NOT NULL,
    catatan_anggota text,
    tanggal_submit timestamp without time zone NOT NULL,
    nilai numeric(5,2) NOT NULL,
    catatan_penilai text,
    modul_id integer,
    pengguna_id integer
);


ALTER TABLE public.pengumpulan OWNER TO postgres;

--
-- Name: pengumpulan_pengumpulan_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.pengumpulan_pengumpulan_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.pengumpulan_pengumpulan_id_seq OWNER TO postgres;

--
-- Name: pengumpulan_pengumpulan_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.pengumpulan_pengumpulan_id_seq OWNED BY public.pengumpulan.pengumpulan_id;


--
-- Name: penilaian_writeup; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.penilaian_writeup (
    penilaian_id integer NOT NULL,
    nilai_writeup numeric(5,2) NOT NULL,
    catatan_evaluasi text,
    tanggal_nilai timestamp without time zone NOT NULL,
    writeup_id integer,
    pengguna_id integer,
    skor numeric(5,2) DEFAULT 0,
    komentar text
);


ALTER TABLE public.penilaian_writeup OWNER TO postgres;

--
-- Name: penilaian_writeup_penilaian_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.penilaian_writeup_penilaian_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.penilaian_writeup_penilaian_id_seq OWNER TO postgres;

--
-- Name: penilaian_writeup_penilaian_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.penilaian_writeup_penilaian_id_seq OWNED BY public.penilaian_writeup.penilaian_id;


--
-- Name: roles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.roles (
    role_id integer NOT NULL,
    nama_role character varying(50) NOT NULL,
    deskripsi text
);


ALTER TABLE public.roles OWNER TO postgres;

--
-- Name: roles_role_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.roles_role_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.roles_role_id_seq OWNER TO postgres;

--
-- Name: roles_role_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.roles_role_id_seq OWNED BY public.roles.role_id;


--
-- Name: submission_ctf; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.submission_ctf (
    submission_id integer NOT NULL,
    submitted_flag character varying(255) NOT NULL,
    is_correct boolean NOT NULL,
    waktu_submit timestamp without time zone NOT NULL,
    challenge_id integer,
    pengguna_id integer
);


ALTER TABLE public.submission_ctf OWNER TO postgres;

--
-- Name: submission_ctf_submission_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.submission_ctf_submission_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.submission_ctf_submission_id_seq OWNER TO postgres;

--
-- Name: submission_ctf_submission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.submission_ctf_submission_id_seq OWNED BY public.submission_ctf.submission_id;


--
-- Name: tryout_event; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tryout_event (
    tryout_id integer NOT NULL,
    judul_tryout character varying(150) NOT NULL,
    waktu_mulai timestamp without time zone NOT NULL,
    waktu_selesai timestamp without time zone NOT NULL,
    deskripsi text,
    pelatih_id integer
);


ALTER TABLE public.tryout_event OWNER TO postgres;

--
-- Name: tryout_event_tryout_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.tryout_event_tryout_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.tryout_event_tryout_id_seq OWNER TO postgres;

--
-- Name: tryout_event_tryout_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.tryout_event_tryout_id_seq OWNED BY public.tryout_event.tryout_id;


--
-- Name: uang_kas; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.uang_kas (
    kas_id integer NOT NULL,
    nominal numeric(12,2) NOT NULL,
    bulan_periode integer NOT NULL,
    tahun_periode integer NOT NULL,
    tanggal_bayar timestamp without time zone NOT NULL,
    status_transaksi character varying(20) NOT NULL,
    pengguna_id integer,
    jenis_transaksi character varying(20) DEFAULT 'Pemasukan'::character varying,
    keterangan text
);


ALTER TABLE public.uang_kas OWNER TO postgres;

--
-- Name: uang_kas_kas_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.uang_kas_kas_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.uang_kas_kas_id_seq OWNER TO postgres;

--
-- Name: uang_kas_kas_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.uang_kas_kas_id_seq OWNED BY public.uang_kas.kas_id;


--
-- Name: write_up; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.write_up (
    writeup_id integer NOT NULL,
    judul character varying(150) NOT NULL,
    link_dokumentasi character varying(255) NOT NULL,
    tanggal_submit timestamp without time zone NOT NULL,
    pelatihan_id integer,
    pengguna_id integer,
    challenge_id integer,
    judul_writeup character varying(200),
    link_dokumen text
);


ALTER TABLE public.write_up OWNER TO postgres;

--
-- Name: write_up_writeup_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.write_up_writeup_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.write_up_writeup_id_seq OWNER TO postgres;

--
-- Name: write_up_writeup_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.write_up_writeup_id_seq OWNED BY public.write_up.writeup_id;


--
-- Name: challenge_event challenge_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.challenge_event ALTER COLUMN challenge_id SET DEFAULT nextval('public.challenge_event_challenge_id_seq'::regclass);


--
-- Name: evaluasi_kesiapan evaluasi_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.evaluasi_kesiapan ALTER COLUMN evaluasi_id SET DEFAULT nextval('public.evaluasi_kesiapan_evaluasi_id_seq'::regclass);


--
-- Name: modul modul_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.modul ALTER COLUMN modul_id SET DEFAULT nextval('public.modul_modul_id_seq'::regclass);


--
-- Name: pelatihan pelatihan_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pelatihan ALTER COLUMN pelatihan_id SET DEFAULT nextval('public.pelatihan_pelatihan_id_seq'::regclass);


--
-- Name: pendaftaran pendaftaran_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pendaftaran ALTER COLUMN pendaftaran_id SET DEFAULT nextval('public.pendaftaran_pendaftaran_id_seq'::regclass);


--
-- Name: pengguna pengguna_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengguna ALTER COLUMN pengguna_id SET DEFAULT nextval('public.pengguna_pengguna_id_seq'::regclass);


--
-- Name: pengumpulan pengumpulan_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengumpulan ALTER COLUMN pengumpulan_id SET DEFAULT nextval('public.pengumpulan_pengumpulan_id_seq'::regclass);


--
-- Name: penilaian_writeup penilaian_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.penilaian_writeup ALTER COLUMN penilaian_id SET DEFAULT nextval('public.penilaian_writeup_penilaian_id_seq'::regclass);


--
-- Name: roles role_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles ALTER COLUMN role_id SET DEFAULT nextval('public.roles_role_id_seq'::regclass);


--
-- Name: submission_ctf submission_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.submission_ctf ALTER COLUMN submission_id SET DEFAULT nextval('public.submission_ctf_submission_id_seq'::regclass);


--
-- Name: tryout_event tryout_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tryout_event ALTER COLUMN tryout_id SET DEFAULT nextval('public.tryout_event_tryout_id_seq'::regclass);


--
-- Name: uang_kas kas_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.uang_kas ALTER COLUMN kas_id SET DEFAULT nextval('public.uang_kas_kas_id_seq'::regclass);


--
-- Name: write_up writeup_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_up ALTER COLUMN writeup_id SET DEFAULT nextval('public.write_up_writeup_id_seq'::regclass);


--
-- Data for Name: challenge_event; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.challenge_event (challenge_id, judul, kategori, deskripsi, flags, poin, link_attachment, tryout_id, hint) FROM stdin;
1	test	Cyber Security	test	test	100	https://simpatik.google.com	1	ada di judul
\.


--
-- Data for Name: evaluasi_kesiapan; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.evaluasi_kesiapan (evaluasi_id, status_kesiapan, catatan_rekomendasi, tanggal_evaluasi, pengguna_id) FROM stdin;
\.


--
-- Data for Name: modul; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.modul (modul_id, judul, link_file, deadline, deskripsi, pelatihan_id) FROM stdin;
1	modul	https://simpatik.unej-ti.cloud	2026-11-28 21:24:00	kerjkana	1
\.


--
-- Data for Name: pelatihan; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.pelatihan (pelatihan_id, nama_pelatihan, tanggal_waktu, lokasi, deskripsi) FROM stdin;
1	LKS-Jember	2026-11-18 21:02:00	Lab TKJ1	Seluruh peserta yang mendaftar di harapkan membawa laptop
2	test	2026-11-18 21:26:00	lab tjkj1	test
\.


--
-- Data for Name: pendaftaran; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.pendaftaran (pendaftaran_id, tanggal_daftar, status_pendaftaran, pengguna_id, pelatihan_id) FROM stdin;
1	2026-11-18 21:07:05.935266	Diterima	3	1
\.


--
-- Data for Name: pengguna; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.pengguna (pengguna_id, username, passwords, nama_lengkap, email, status_aktif, role_id, status_kesiapan, catatan_evaluasi) FROM stdin;
2	admin	P@ssw0rd	Admin	admin@gmail.com	t	1	Belum Dievaluasi	\N
4	materi	P@ssw0rd	pemateri	materi@unej.ac.id	t	2	Belum Dievaluasi	\N
5	guru	P@ssw0rd	guru	guru@unej.ac.id	t	4	Belum Dievaluasi	\N
3	bian	P@ssw0rd	Bian Alfarizi	bian@mail.unej.ac.id	t	3	Siap Lomba	jos
\.


--
-- Data for Name: pengumpulan; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.pengumpulan (pengumpulan_id, link_jawaban, catatan_anggota, tanggal_submit, nilai, catatan_penilai, modul_id, pengguna_id) FROM stdin;
1	https://google.com	gdsfa	2026-11-18 21:38:12.293358	100.00	sip	1	3
\.


--
-- Data for Name: penilaian_writeup; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.penilaian_writeup (penilaian_id, nilai_writeup, catatan_evaluasi, tanggal_nilai, writeup_id, pengguna_id, skor, komentar) FROM stdin;
\.


--
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.roles (role_id, nama_role, deskripsi) FROM stdin;
1	Admin	Pengelola sistem SIMPATIK
2	Pemateri	Penyedia materi dan soal
3	Anggota	Siswa peserta pelatihan
4	Pembimbing	Guru pendamping dan penilai
\.


--
-- Data for Name: submission_ctf; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.submission_ctf (submission_id, submitted_flag, is_correct, waktu_submit, challenge_id, pengguna_id) FROM stdin;
1	test	t	2026-11-18 22:18:10.656599	1	3
\.


--
-- Data for Name: tryout_event; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.tryout_event (tryout_id, judul_tryout, waktu_mulai, waktu_selesai, deskripsi, pelatih_id) FROM stdin;
1	ctfd	2026-11-18 22:04:00	2026-11-19 22:04:00	test	1
\.


--
-- Data for Name: uang_kas; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.uang_kas (kas_id, nominal, bulan_periode, tahun_periode, tanggal_bayar, status_transaksi, pengguna_id, jenis_transaksi, keterangan) FROM stdin;
1	200000.00	11	2026	2026-11-18 21:26:37.050697	Lunas	3	Pemasukan	
\.


--
-- Data for Name: write_up; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.write_up (writeup_id, judul, link_dokumentasi, tanggal_submit, pelatihan_id, pengguna_id, challenge_id, judul_writeup, link_dokumen) FROM stdin;
\.


--
-- Name: challenge_event_challenge_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.challenge_event_challenge_id_seq', 1, true);


--
-- Name: evaluasi_kesiapan_evaluasi_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.evaluasi_kesiapan_evaluasi_id_seq', 1, false);


--
-- Name: modul_modul_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.modul_modul_id_seq', 1, true);


--
-- Name: pelatihan_pelatihan_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.pelatihan_pelatihan_id_seq', 2, true);


--
-- Name: pendaftaran_pendaftaran_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.pendaftaran_pendaftaran_id_seq', 1, true);


--
-- Name: pengguna_pengguna_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.pengguna_pengguna_id_seq', 5, true);


--
-- Name: pengumpulan_pengumpulan_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.pengumpulan_pengumpulan_id_seq', 1, true);


--
-- Name: penilaian_writeup_penilaian_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.penilaian_writeup_penilaian_id_seq', 1, false);


--
-- Name: roles_role_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.roles_role_id_seq', 1, false);


--
-- Name: submission_ctf_submission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.submission_ctf_submission_id_seq', 1, true);


--
-- Name: tryout_event_tryout_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.tryout_event_tryout_id_seq', 1, true);


--
-- Name: uang_kas_kas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.uang_kas_kas_id_seq', 1, true);


--
-- Name: write_up_writeup_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.write_up_writeup_id_seq', 1, false);


--
-- Name: challenge_event challenge_event_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.challenge_event
    ADD CONSTRAINT challenge_event_pkey PRIMARY KEY (challenge_id);


--
-- Name: evaluasi_kesiapan evaluasi_kesiapan_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.evaluasi_kesiapan
    ADD CONSTRAINT evaluasi_kesiapan_pkey PRIMARY KEY (evaluasi_id);


--
-- Name: modul modul_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.modul
    ADD CONSTRAINT modul_pkey PRIMARY KEY (modul_id);


--
-- Name: pelatihan pelatihan_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pelatihan
    ADD CONSTRAINT pelatihan_pkey PRIMARY KEY (pelatihan_id);


--
-- Name: pendaftaran pendaftaran_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pendaftaran
    ADD CONSTRAINT pendaftaran_pkey PRIMARY KEY (pendaftaran_id);


--
-- Name: pengguna pengguna_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengguna
    ADD CONSTRAINT pengguna_pkey PRIMARY KEY (pengguna_id);


--
-- Name: pengumpulan pengumpulan_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengumpulan
    ADD CONSTRAINT pengumpulan_pkey PRIMARY KEY (pengumpulan_id);


--
-- Name: penilaian_writeup penilaian_writeup_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.penilaian_writeup
    ADD CONSTRAINT penilaian_writeup_pkey PRIMARY KEY (penilaian_id);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (role_id);


--
-- Name: submission_ctf submission_ctf_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.submission_ctf
    ADD CONSTRAINT submission_ctf_pkey PRIMARY KEY (submission_id);


--
-- Name: tryout_event tryout_event_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tryout_event
    ADD CONSTRAINT tryout_event_pkey PRIMARY KEY (tryout_id);


--
-- Name: uang_kas uang_kas_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.uang_kas
    ADD CONSTRAINT uang_kas_pkey PRIMARY KEY (kas_id);


--
-- Name: write_up write_up_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_up
    ADD CONSTRAINT write_up_pkey PRIMARY KEY (writeup_id);


--
-- Name: challenge_event challenge_event_tryout_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.challenge_event
    ADD CONSTRAINT challenge_event_tryout_id_fkey FOREIGN KEY (tryout_id) REFERENCES public.tryout_event(tryout_id);


--
-- Name: evaluasi_kesiapan evaluasi_kesiapan_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.evaluasi_kesiapan
    ADD CONSTRAINT evaluasi_kesiapan_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: modul modul_pelatihan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.modul
    ADD CONSTRAINT modul_pelatihan_id_fkey FOREIGN KEY (pelatihan_id) REFERENCES public.pelatihan(pelatihan_id);


--
-- Name: pendaftaran pendaftaran_pelatihan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pendaftaran
    ADD CONSTRAINT pendaftaran_pelatihan_id_fkey FOREIGN KEY (pelatihan_id) REFERENCES public.pelatihan(pelatihan_id);


--
-- Name: pendaftaran pendaftaran_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pendaftaran
    ADD CONSTRAINT pendaftaran_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: pengguna pengguna_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengguna
    ADD CONSTRAINT pengguna_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(role_id);


--
-- Name: pengumpulan pengumpulan_modul_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengumpulan
    ADD CONSTRAINT pengumpulan_modul_id_fkey FOREIGN KEY (modul_id) REFERENCES public.modul(modul_id);


--
-- Name: pengumpulan pengumpulan_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.pengumpulan
    ADD CONSTRAINT pengumpulan_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: penilaian_writeup penilaian_writeup_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.penilaian_writeup
    ADD CONSTRAINT penilaian_writeup_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: penilaian_writeup penilaian_writeup_writeup_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.penilaian_writeup
    ADD CONSTRAINT penilaian_writeup_writeup_id_fkey FOREIGN KEY (writeup_id) REFERENCES public.write_up(writeup_id);


--
-- Name: submission_ctf submission_ctf_challenge_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.submission_ctf
    ADD CONSTRAINT submission_ctf_challenge_id_fkey FOREIGN KEY (challenge_id) REFERENCES public.challenge_event(challenge_id);


--
-- Name: submission_ctf submission_ctf_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.submission_ctf
    ADD CONSTRAINT submission_ctf_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: tryout_event tryout_event_pelatih_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tryout_event
    ADD CONSTRAINT tryout_event_pelatih_id_fkey FOREIGN KEY (pelatih_id) REFERENCES public.pelatihan(pelatihan_id);


--
-- Name: uang_kas uang_kas_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.uang_kas
    ADD CONSTRAINT uang_kas_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- Name: write_up write_up_challenge_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_up
    ADD CONSTRAINT write_up_challenge_id_fkey FOREIGN KEY (challenge_id) REFERENCES public.challenge_event(challenge_id);


--
-- Name: write_up write_up_pelatihan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_up
    ADD CONSTRAINT write_up_pelatihan_id_fkey FOREIGN KEY (pelatihan_id) REFERENCES public.pelatihan(pelatihan_id);


--
-- Name: write_up write_up_pengguna_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.write_up
    ADD CONSTRAINT write_up_pengguna_id_fkey FOREIGN KEY (pengguna_id) REFERENCES public.pengguna(pengguna_id);


--
-- PostgreSQL database dump complete
--

\unrestrict hpU4aefacReTyKIrHdVcZEcu9sly92irZMtao2yuJe1Xr76k41Z7vw6WNi0BZWJ

