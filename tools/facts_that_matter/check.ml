(* Is S736_2.FactsThatMatter right? Run by tools/test_facts_that_matter.sh.

   1. Nothing is missing. For every item in the pool, every country, every
      activity, deemed or not: take random answers, then give every fact that is
      NOT listed another random answer, all at once, and then the blank answer.
      No result of GeneralProhibitions may change. Changing them all at once
      also finds facts that only matter together.
   2. Nothing is extra. For random circumstances, each listed fact must change a
      result for some answers to the others.
      Every fact must be listed somewhere.
   3. The list for "not known whether deemed" is the two lists together, and no
      list names a fact twice.

   1 and 2 are also done for §§ 742.4(a) and 742.6(a) each on its own.

   This is evidence, not proof: it is only as good as the answers it draws. The
   places are drawn from countries the rules treat differently (among them
   supplement no. 4 to part 742) half of the time, and from all of them
   otherwise. *)

module T = Ear_types
module G = Supp1_740_country_groups.Country
module C = Supp1_738_country_chart.Column
module P = S734_13.Place
module F = S742_6.RsFacts
module RF = S742_6.Fact
module NF = S736_2.NsOnlyFact
module N = S736_2.NsOnlyFacts
module GP = S736_2.GeneralProhibitions_in

(* The same numbers with every version of OCaml. *)
let seed = ref 20261222
let below n =
  seed := ((!seed * 1103515245) + 12345) land 0x3fffffff;
  (!seed lsr 8) mod n
let coin () = below 2 = 0
let pick a = a.(below (Array.length a))
let some_of a = Array.init (below 3) (fun _ -> pick a)

let countries = Array.map fst Pools.countries
let telling =
  G.[| China; HongKong; Macau; Russia; Venezuela; Belarus; Germany; UnitedKingdom;
       Canada; Australia; Japan; Switzerland; Liechtenstein; Austria; India;
       SouthKorea; Singapore; Malaysia; Israel; UnitedArabEmirates; SaudiArabia;
       Kazakhstan; Pakistan; Iraq; Chad |]
let country () = pick (if coin () then telling else countries)
let place () = if below 5 = 0 then P.UnitedStates else P.Abroad (country ())
let places () = Array.init (below 3) (fun _ -> place ())

let eccn (cat, grp, num, path) =
  T.Classification.Ccl
    { T.Eccn.category = Z.of_int cat; product_group = grp;
      entry_number = Z.of_int num; paragraph = Array.of_list path }
let l n = T.ParagraphStep.Letter (Z.of_int n)
let n n = T.ParagraphStep.Numeral (Z.of_int n)

let items =
  Array.concat
    [ Array.of_list
        (List.map
           (fun (c, g, k, p) -> eccn (c, g, k, List.map l p))
           Pools.named);
      Array.map (fun e -> T.Classification.Ccl e) S734_4.sme_list;
      Array.map eccn
        T.ProductGroup.
          [| (6, A, 3, [ l 2; n 4; l 2 ]); (6, A, 3, [ l 2; n 4; l 2; n 1 ]);
             (6, A, 3, [ l 2; n 4 ]); (6, A, 3, [ l 2; n 4; l 1 ]);
             (3, B, 1, []); (3, B, 1, [ l 1 ]); (3, A, 90, [ l 1 ]);
             (9, A, 515, [ l 25 ]); (9, A, 515, [ l 1 ]); (9, E, 515, [ l 25; n 1 ]);
             (9, A, 515, []); (0, A, 606, [ l 25 ]); (3, A, 611, [ l 25; n 3 ]);
             (0, A, 606, [ l 1 ]); (2, B, 999, [ l 8; n 2 ]);
             (5, A, 1, [ l 6; n 1 ]); (5, E, 1, [ l 1 ]);
             (2, A, 0, [ l 1 ]); (7, D, 4, []) |];
      [| T.Classification.Ear99 |] ]

let blank_rs =
  { F.frame_rate_over_60_hz = false; over_111000_elements = false;
    to_be_embedded_in_civil_product = false;
    fully_packaged_consumer_product = false; authorized_under_a_2_iii = false;
    authorized_under_a_2_v = false;
    military_deployment = S742_6.Deployment.NotADeployment;
    entity_location = P.UnitedStates;
    entity_in_equivalent_controls_country = false;
    entity_and_parent_headquarters = [||]; for_items = [||];
    exported_from = P.UnitedStates; developer_and_parent_headquarters = [||];
    direct_product_of_software_subject_to_ear = false;
    for_production_of_listed_commodities = false;
    ultimate_consignee_and_parent_headquarters = [||];
    end_users_and_parents_headquarters = [||]; follows_743_10_reporting = false;
    consignee_and_all_end_users_approved_in_uae = false;
    for_international_space_station = false; rs_entry_references_a_10 = false;
    rs_entry_references_a_15 = false; employed_as_of_2024_09_06 = false;
    prohibited_person_under_part_744 = false; to_footnote_5_entity = false }
let blank_ns =
  { N.ns_entry_references_a_5 = false; for_items_named_in_a_5_ii_B = false }

let for_items () = some_of items

let random_rs () =
  { F.frame_rate_over_60_hz = coin (); over_111000_elements = coin ();
    to_be_embedded_in_civil_product = coin ();
    fully_packaged_consumer_product = coin (); authorized_under_a_2_iii = coin ();
    authorized_under_a_2_v = coin ();
    military_deployment =
      (if coin () then S742_6.Deployment.NotADeployment
       else S742_6.Deployment.DeploymentByUnitOf (place ()));
    entity_location = place ();
    entity_in_equivalent_controls_country = coin ();
    entity_and_parent_headquarters = places (); for_items = for_items ();
    exported_from = place (); developer_and_parent_headquarters = places ();
    direct_product_of_software_subject_to_ear = coin ();
    for_production_of_listed_commodities = coin ();
    ultimate_consignee_and_parent_headquarters = places ();
    end_users_and_parents_headquarters = places ();
    follows_743_10_reporting = coin ();
    consignee_and_all_end_users_approved_in_uae = coin ();
    for_international_space_station = coin (); rs_entry_references_a_10 = coin ();
    rs_entry_references_a_15 = coin (); employed_as_of_2024_09_06 = coin ();
    prohibited_person_under_part_744 = coin (); to_footnote_5_entity = coin () }
let random_ns () =
  { N.ns_entry_references_a_5 = coin (); for_items_named_in_a_5_ii_B = coin () }

(* The answer to one fact in [r], put into [x]. A new fact does not compile
   until it is added here. *)
let set_rs (r : F.t) (x : F.t) : RF.t -> F.t = function
  | FrameRateOver60Hz -> { x with frame_rate_over_60_hz = r.frame_rate_over_60_hz }
  | Over111000Elements -> { x with over_111000_elements = r.over_111000_elements }
  | ToBeEmbeddedInCivilProduct -> { x with to_be_embedded_in_civil_product = r.to_be_embedded_in_civil_product }
  | FullyPackagedConsumerProduct -> { x with fully_packaged_consumer_product = r.fully_packaged_consumer_product }
  | AuthorizedUnderA2Iii -> { x with authorized_under_a_2_iii = r.authorized_under_a_2_iii }
  | AuthorizedUnderA2V -> { x with authorized_under_a_2_v = r.authorized_under_a_2_v }
  | MilitaryDeployment -> { x with military_deployment = r.military_deployment }
  | EntityLocation -> { x with entity_location = r.entity_location }
  | EntityInEquivalentControlsCountry -> { x with entity_in_equivalent_controls_country = r.entity_in_equivalent_controls_country }
  | EntityAndParentHeadquarters -> { x with entity_and_parent_headquarters = r.entity_and_parent_headquarters }
  | ExportedFrom -> { x with exported_from = r.exported_from }
  | DeveloperAndParentHeadquarters -> { x with developer_and_parent_headquarters = r.developer_and_parent_headquarters }
  | DirectProductOfSoftwareSubjectToEar -> { x with direct_product_of_software_subject_to_ear = r.direct_product_of_software_subject_to_ear }
  | ForProductionOfListedCommodities -> { x with for_production_of_listed_commodities = r.for_production_of_listed_commodities }
  | UltimateConsigneeAndParentHeadquarters -> { x with ultimate_consignee_and_parent_headquarters = r.ultimate_consignee_and_parent_headquarters }
  | EndUsersAndParentsHeadquarters -> { x with end_users_and_parents_headquarters = r.end_users_and_parents_headquarters }
  | Follows74310Reporting -> { x with follows_743_10_reporting = r.follows_743_10_reporting }
  | ConsigneeAndAllEndUsersApprovedInUae -> { x with consignee_and_all_end_users_approved_in_uae = r.consignee_and_all_end_users_approved_in_uae }
  | ForInternationalSpaceStation -> { x with for_international_space_station = r.for_international_space_station }
  | RsEntryReferencesA10 -> { x with rs_entry_references_a_10 = r.rs_entry_references_a_10 }
  | RsEntryReferencesA15 -> { x with rs_entry_references_a_15 = r.rs_entry_references_a_15 }
  | EmployedAsOf20240906 -> { x with employed_as_of_2024_09_06 = r.employed_as_of_2024_09_06 }
  | ProhibitedPersonUnderPart744 -> { x with prohibited_person_under_part_744 = r.prohibited_person_under_part_744 }
  | ToFootnote5Entity -> { x with to_footnote_5_entity = r.to_footnote_5_entity }
let set_ns (r : N.t) (x : N.t) : NF.t -> N.t = function
  | NsEntryReferencesA5 -> { x with ns_entry_references_a_5 = r.ns_entry_references_a_5 }
  | ForItemsNamedInA5IiB -> { x with for_items_named_in_a_5_ii_B = r.for_items_named_in_a_5_ii_B }

(* From [other], keep [a]'s answers to the listed facts, and what the item is
   for, which FactsThatMatter does not cover. *)
let keep_listed (listed : S736_2.FactsThatMatter.t) (a_ns, a_rs) (o_ns, o_rs) =
  ( Array.fold_left (set_ns a_ns) o_ns listed.ns_facts,
    Array.fold_left (set_rs a_rs)
      { o_rs with F.for_items = a_rs.F.for_items } listed.rs_facts )

type circumstances = {
  item : T.Classification.t; destination : G.t;
  activity : S736_2.Activity.t; deemed : bool }

let all_columns = C.[| NS1; NS2; RS1; RS2; AT1 |]
let random_columns () =
  Array.of_list (List.filter (fun _ -> coin ()) (Array.to_list all_columns))

(* How the item comes to be subject to the EAR. [Noticed]: BIS has said so, and
   § 734.9(k) catches every item it lists. [Us_circuit n]: it contains a U.S.-origin
   integrated circuit worth n percent, so that § 734.4(a)(8) can reach it, and
   whether it is subject to the EAR can turn on the facts about the entity
   (issue #184). *)
type ground = Noticed | Us_circuit of int
let grounds = [| Noticed; Us_circuit 1; Us_circuit 40 |]

let de_minimis = function
  | Noticed -> Test_helpers.no_us_content
  | Us_circuit percent ->
    let dollars = Catala_runtime.money_of_units_int in
    { Test_helpers.no_us_content with
      total_value = dollars 100;
      us_content =
        [| { (Test_helpers.us_content S734_4.Form.Commodity
                (eccn (3, T.ProductGroup.A, 1, [])) (dollars percent)) with
             integrated_circuit = true } |] }

(* Subject to the EAR, so that §§ 742.4(a) and 742.6(a) are read. *)
let transaction =
  { Test_helpers.nothing_known with informed_by_bis_subject_to_ear = true;
    destinations_known = [| G.China |] }

(* A direct product of U.S. 3E992 "technology": § 734.9(k) then catches every
   item it lists, without which the exclusions of §§ 742.4(a)(4)(ii) and
   742.6(a)(6)(i)(A)(2) could not apply and their facts would never matter. *)
let item c =
  { (Test_helpers.foreign_item c.item) with
    direct_product_of =
      [| Test_helpers.us_origin (eccn (3, T.ProductGroup.E, 992, [])) |] }

(* Whether §§ 734.4(a)(8) and 734.9(k) can reach the item: commodities only. *)
let can_be_sme c =
  match c.item with
  | T.Classification.Ear99 -> false
  | Ccl _ -> T.matches_any c.item S734_4.sme_list

let run ground c columns (ns_facts_in, rs_facts_in) =
  S736_2.general_prohibitions
    { GP.item_in =
        (if ground = Noticed then item c else Test_helpers.foreign_item c.item); destination_in = c.destination;
      activity_in = c.activity; deemed_in = c.deemed;
      transaction_in =
        (if ground = Noticed then transaction else Test_helpers.nothing_known);
      scope_facts_in = Test_helpers.foreign_made;
      de_minimis_facts_in = de_minimis ground;
      chart_facts_in =
        { S736_2.ChartFacts.columns; refers_to_other_provision = false;
          listed_in_footnote_10 = false };
      ns_facts_in; rs_facts_in;
      (* § 746.8(a)'s own facts are not covered by FactsThatMatter. *)
      russia_facts_in = Test_helpers.no_russia_facts }

let listed_for c deemed =
  S736_2.facts_that_matter
    { S736_2.FactsThatMatter_in.classification_in = c.item;
      destination_in = c.destination; activity_in = c.activity; deemed_in = deemed }
let listed c = listed_for c (if c.deemed then S736_2.Deemed.Yes else S736_2.Deemed.No)

let name pool x = List.assoc x (Array.to_list pool)
let rs_name = name Pools.rs_facts
let ns_name = name Pools.ns_facts
let describe c =
  Printf.sprintf "%s to %s, %s%s"
    (match c.item with
     | Ear99 -> "EAR99"
     | Ccl e ->
       Z.to_string e.category
       ^ (match e.product_group with A -> "A" | B -> "B" | C -> "C" | D -> "D" | E -> "E")
       ^ Printf.sprintf "%03d" (Z.to_int e.entry_number)
       ^ String.concat ""
           (List.map
              (function
                | T.ParagraphStep.Letter k -> Printf.sprintf ".%c" (Char.chr (96 + Z.to_int k))
                | Numeral k -> "." ^ Z.to_string k)
              (Array.to_list e.paragraph)))
    (name Pools.countries c.destination)
    (match c.activity with Export -> "export" | Reexport -> "reexport" | TransferInCountry -> "transfer")
    (if c.deemed then ", deemed" else "")

let failures = Hashtbl.create 16
let fail kind what c =
  let key = kind ^ ": " ^ what in
  if not (Hashtbl.mem failures key) then Hashtbl.replace failures key (describe c)

let activities = S736_2.Activity.[| Export; Reexport; TransferInCountry |]
let sorted a = List.sort compare (Array.to_list a)

let check_nothing_missing draws c =
  let list = listed c in
  (* § 734.4(a)(8) reaches only these items: try each way for them. *)
  let ways = if can_be_sme c then grounds else [| Noticed |] in
  for draw = 0 to (draws * Array.length ways) - 1 do
    let run = run ways.(draw mod Array.length ways) in
    let columns = random_columns () in
    let a = (random_ns (), random_rs ()) in
    let expected = run c columns a in
    List.iter
      (fun other ->
        if run c columns (keep_listed list a other) <> expected then begin
          (* Name the facts that do it alone, if any does. *)
          let (o_ns, o_rs) = keep_listed list a other and (a_ns, a_rs) = a in
          let alone = ref false in
          let try_one nm x =
            if run c columns x <> expected then begin
              alone := true; fail "MISSING" nm c end in
          Array.iter
            (fun (f, nm) -> try_one nm (a_ns, set_rs o_rs a_rs f)) Pools.rs_facts;
          Array.iter
            (fun (f, nm) -> try_one nm (set_ns o_ns a_ns f, a_rs)) Pools.ns_facts;
          if not !alone then fail "MISSING" "facts that matter only together" c
        end)
      [ (random_ns (), random_rs ()); (blank_ns, blank_rs) ]
  done

let tries = 60000

(* Each section on its own: §§ 742.4(a) and 742.6(a) share facts, so the list of
   one section could hide an error in the other's. For § 742.4(a), a fact is one
   of S742_4.NsFacts here, not one of the user's. *)
module Q = S742_4.NsFacts
let set_q (r : Q.t) (x : Q.t) : S742_4.Fact.t -> Q.t = function
  | Camera111000Elements60HzOrLess -> { x with camera_111000_elements_60_hz_or_less = r.camera_111000_elements_60_hz_or_less }
  | CameraUnder7426A2Authorization -> { x with camera_under_742_6_a_2_authorization = r.camera_under_742_6_a_2_authorization }
  | EntityLocation -> { x with entity_location = r.entity_location }
  | EntityInEquivalentControlsCountry -> { x with entity_in_equivalent_controls_country = r.entity_in_equivalent_controls_country }
  | EntityAndParentHeadquarters -> { x with entity_and_parent_headquarters = r.entity_and_parent_headquarters }
  | NsEntryReferencesA5 -> { x with ns_entry_references_a_5 = r.ns_entry_references_a_5 }
  | ForItemsNamedInA5IiB -> { x with for_items_named_in_a_5_ii_B = r.for_items_named_in_a_5_ii_B }
  | EmployedAsOf20240906 -> { x with employed_as_of_2024_09_06 = r.employed_as_of_2024_09_06 }
  | ProhibitedPersonUnderPart744 -> { x with prohibited_person_under_part_744 = r.prohibited_person_under_part_744 }

(* [find_extra]: look for facts that need not be listed, instead of missing ones. *)
let check_section ~find_extra section c ~list ~random ~set ~run =
  let what = "a fact in " ^ section ^ ".facts_that_matter" in
  if find_extra then
    Array.iter (fun f ->
      let rec go k =
        k > 0
        && (let columns = random_columns () and a = random () in
            run columns a <> run columns (set (random ()) a f) || go (k - 1)) in
      if not (go tries) then fail "EXTRA" what c) list
  else
    let columns = random_columns () and a = random () in
    if run columns (Array.fold_left (set a) (random ()) list) <> run columns a
    then fail "MISSING" what c

let run_742_6 c activity hong_kong_as_china_in columns facts =
  S742_6.rs_paragraphs
    { S742_6.RsParagraphs_in.hong_kong_as_china_in; classification_in = c.item;
      columns_in = columns; activity_in = activity; deemed_in = c.deemed;
      destination_in = c.destination; facts_in = facts;
      (* Not facts of the user's: S736_2 computes them. With the first true,
         § 742.6(a)(11) requires nothing, whatever the facts; with the second
         false, the exclusions of (a)(6)(i)(A)(2)(ii) and (iii) never apply. It is
         true only for an item that S736_2 could find it true for. *)
      subject_under_734_4_a_9_or_734_9_e_3_in = false;
      subject_under_734_4_a_8_or_734_9_k_in = can_be_sme c }

let check_sections ~find_extra c =
  let hong_kong_as_china = coin () in
  let activity = S736_2.activity_734_13 c.activity in
  let k =
    { S742_4.Circumstances.classification = c.item; activity; deemed = c.deemed;
      destination = c.destination; hong_kong_as_china } in
  check_section ~find_extra "S742_4" c ~list:(S742_4.facts_that_matter k)
    ~random:(fun () -> S736_2.ns_facts_of (random_ns ()) (random_rs ()))
    ~set:set_q
    ~run:(fun columns facts ->
      S742_4.ns_paragraphs
        { S742_4.NsParagraphs_in.hong_kong_as_china_in = hong_kong_as_china;
          classification_in = c.item; columns_in = columns;
          activity_in = activity; deemed_in = c.deemed;
          destination_in = c.destination; facts_in = facts;
          (* As for § 742.6(a), above. *)
          subject_under_734_4_a_8_or_734_9_k_in = can_be_sme c });
  (* What the item is for is the same in both runs, as it is never listed. *)
  let for_items = for_items () in
  check_section ~find_extra "S742_6" c ~list:(S742_6.facts_that_matter k)
    ~random:(fun () ->
      if find_extra then random_rs () else { (random_rs ()) with F.for_items })
    ~set:set_rs ~run:(run_742_6 c activity hong_kong_as_china)

let check_nothing_extra c =
  let list = listed c in
  let witness change =
    let rec go k =
      k > 0
      && (let run = run (if can_be_sme c then pick grounds else Noticed) in
          let columns = random_columns () in
          let a = (random_ns (), random_rs ()) in
          run c columns a <> run c columns (change a (random_ns (), random_rs ()))
          || go (k - 1)) in
    go tries in
  let check nm change =
    if not (witness change) then fail "EXTRA" nm c in
  Array.iter
    (fun f -> check (rs_name f) (fun (n, r) (_, o) -> (n, set_rs o r f)))
    list.rs_facts;
  Array.iter
    (fun f -> check (ns_name f) (fun (n, r) (o, _) -> (set_ns o n f, r)))
    list.ns_facts

let () =
  let arg k d = if Array.length Sys.argv > k then int_of_string Sys.argv.(k) else d in
  let draws = arg 1 3 and extra = arg 2 6000 in
  let count = ref 0 in
  (* For each fact, some circumstances that list it. *)
  let seen = Hashtbl.create 32 in
  Array.iter (fun item ->
    Array.iter (fun destination ->
      Array.iter (fun activity ->
        List.iter (fun deemed ->
          let c = { item; destination; activity; deemed } in
          incr count;
          check_nothing_missing draws c;
          check_sections ~find_extra:false c;
          let l = listed c in
          let see nm = if not (Hashtbl.mem seen nm) then Hashtbl.replace seen nm c in
          Array.iter (fun f -> see (rs_name f)) l.rs_facts;
          Array.iter (fun f -> see (ns_name f)) l.ns_facts;
          if List.length (List.sort_uniq compare (sorted l.rs_facts))
             <> Array.length l.rs_facts then fail "TWICE" "a fact" c;
          if deemed then begin
            let y = listed_for c Yes and no = listed_for c No
            and u = listed_for c NotKnown in
            let same a b u =
              List.sort_uniq compare (sorted a @ sorted b) = sorted u in
            if not (same y.rs_facts no.rs_facts u.rs_facts
                    && same y.ns_facts no.ns_facts u.ns_facts)
            then fail "NOT KNOWN" "is not both lists" c
          end)
          [ false; true ]) activities) countries) items;
  let no_extra c = check_nothing_extra c; check_sections ~find_extra:true c in
  Hashtbl.iter (fun _ c -> no_extra c) seen;
  for _ = 1 to extra do
    no_extra
      { item = pick items; destination = country (); activity = pick activities;
        deemed = below 3 = 0 }
  done;
  Printf.printf
    "%d items, %d countries: %d circumstances, %d random answers each; %d of the %d facts listed; %d more circumstances for listed facts.\n"
    (Array.length items) (Array.length countries) !count draws
    (Hashtbl.length seen)
    (Array.length Pools.rs_facts + Array.length Pools.ns_facts) extra;
  let every = Array.append (Array.map snd Pools.rs_facts) (Array.map snd Pools.ns_facts) in
  Array.iter
    (fun nm -> if not (Hashtbl.mem seen nm) then
        Hashtbl.replace failures ("NEVER LISTED: " ^ nm) "in any circumstances")
    every;
  Hashtbl.iter (fun k c -> Printf.printf "%s (%s)\n" k c) failures;
  if Hashtbl.length failures > 0 then exit 1;
  print_endline "Facts that matter: nothing missing, nothing extra."
