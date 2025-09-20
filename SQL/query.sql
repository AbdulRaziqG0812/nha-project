use work;
create table tenderform(
tender_id int auto_increment primary key,
title varchar(255),
section varchar(255),
region varchar(255),
uploding_date date,
closing_date date ,
PPRA_uploding_date date,
PPRA_closing_date date,
ts_no varchar(255),
ts_link varchar(255),
Amount int,
Memo_No int,
Memo_date date,
PR_Memo_No int,
PR_Memo_Date date,
Cheque_No int,
Cheque_date date
);

create table TBL_Tender_Detail(
td_id int auto_increment primary key,
title varchar(255),
uploding_date date,
closing_date date ,
PPRA_uploding_date date,
PPRA_closing_date date,
Ev_pcn_no int,
Ev_pcn_Link varchar(255),
Amount varchar(255),
Memo_No int,
Memo_date date,
PR_Memo_No int,
PR_Memo_Date date,
Cheque_No int,
Cheque_date date
);

create table regions(
region_id int auto_increment primary key,
title text
);
create table section(
section_id int auto_increment primary key,
title text
);

create table TBL_Tender_D_type(
tdt_id int auto_increment primary key,
title text
);
create table login(
id int auto_increment primary key,
username varchar(255),
password varchar(255) 
);

create table register(
id int auto_increment primary key,
username varchar(255),
email varchar(255) unique,
password varchar(255),
confirm_password varchar(255) 
);
