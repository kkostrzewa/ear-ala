(* Is S740_2.FactsThatMatter right? Run by tools/test_facts_that_matter.sh,
   with check.ml, which does the same for S736_2.FactsThatMatter.

   For every item in the pool and every activity: every country with some
   provisions drawn at random, and every provision with the countries in
   [telling].

   1. Nothing is missing. Take random answers and random Country Chart columns.
      For each restriction, give every fact that is NOT listed for it another
      random answer, all at once, and then the blank answer. Whether the
      restriction applies may not change.
   2. Nothing is extra. Each listed fact must, alone, change its restriction for
      some answers to the others. Every fact must be listed somewhere.

   This is evidence, not proof: it is only as good as the answers it draws. *)

module T = Ear_types
module G = Supp1_740_country_groups.Country
module C = Supp1_738_country_chart.Column
module M = S740_2
module F = M.RestrictionFacts
module A = S736_2.Activity

(* The same numbers with every version of OCaml. *)
let seed = ref 20261223
let below n =
  seed := ((!seed * 1103515245) + 12345) land 0x3fffffff;
  (!seed lsr 8) mod n
let coin () = below 2 = 0
let pick a = a.(below (Array.length a))

let countries = Array.map fst Pools.countries
(* Countries the places are drawn from half of the time. *)
let telling = G.[| China; HongKong; Macau; Russia; Germany; Vietnam; UnitedArabEmirates |]
let places () =
  Array.init (below 3) (fun _ -> pick (if coin () then telling else countries))
(* Dollars on both sides of the thresholds of § 740.2(a)(15), (16) and (23). *)
let value () =
  Catala_runtime.money_of_units_int
    (pick [| 0; 3_999_999; 4_000_000; 13_999_999; 14_000_000; 24_999_999; 25_000_000 |])

let eccn (cat, grp, num, path) =
  T.Classification.Ccl
    { T.Eccn.category = Z.of_int cat; product_group = grp;
      entry_number = Z.of_int num; paragraph = Array.of_list path }
let l n = T.ParagraphStep.Letter (Z.of_int n)
let n n = T.ParagraphStep.Numeral (Z.of_int n)
let items =
  Array.concat
    [ Array.of_list (List.map eccn Pools.items_740_2);
      Array.map eccn
        T.ProductGroup.
          [| (9, A, 515, [ l 24 ]); (9, A, 610, [ l 24 ]); (0, A, 606, [ l 1 ]);
             (3, A, 90, []); (3, A, 90, [ l 1 ]); (3, B, 1, []);
             (2, B, 999, [ l 8; n 2 ]); (0, A, 521, []); (0, E, 521, []);
             (3, A, 1, [ l 1 ]); (5, A, 2, []) |];
      [| T.Classification.Ear99 |] ]

let provision section path =
  { M.Provision.section = Z.of_int section; paragraph = Array.of_list path }
let ar k = M.CfrStep.Ar (Z.of_int k)
let lo k = M.CfrStep.Lo (Z.of_int k)
let ro k = M.CfrStep.Ro (Z.of_int k)
let provisions =
  Array.append
    (Array.of_list (List.map (fun (s, p) -> provision s p) Pools.provisions))
    (* LVS, GBS, and provisions no restriction names, or not so precisely. *)
    [| provision 3 []; provision 4 []; provision 6 []; provision 9 [];
       provision 9 [ lo 1; ar 2 ]; provision 11 []; provision 13 [];
       provision 15 [ lo 2; ar 2; ro 2 ]; provision 15 [ lo 2; ar 5 ];
       provision 16 [ lo 1 ]; provision 17 []; provision 20 [ lo 3; ar 2 ] |]

let blank =
  { F.authorization_suspended_or_revoked = false;
    interception_item = false;
    interception_technology = false;
    consigned_to_usg_official_use = false;
    subject_to_742_7 = false;
    mt_part_of_vehicle_or_replacement_quantities = false;
    mt_one_for_one_replacement = false;
    license_required_by_limited_sanction = false;
    listed_in_part_746 = false;
    infrared_or_image_intensifier_technology = false;
    associated_3d_3e_software_or_technology = false;
    a9_ii_other_listed_item = false;
    recipient_headquarters = [||];
    subject_to_742_11 = false;
    shipped_from = [||];
    manufactured_in = [||];
    item_specific_0y521_exception = false;
    contract_600_series_mde_value = Catala_runtime.money_of_units_int 0;
    usg_end_user = false;
    party_on_unverified_list = false;
    hk_import_license_or_statement = false;
    hk_export_license_or_statement = false;
    usml_i_h_2_defense_article = false;
    eligible_for_740_24 = false;
    firearms_value = Catala_runtime.money_of_units_int 0;
    to_usg_personnel_or_agencies = false;
    nato_agency_official_use = false;
    uae_parties_approved_for_sta = false;
    a27_technology_for_listed_commodities = false;
    exclusive_jurisdiction_of_other_agency = false;
    bis_notice_required_not_submitted = false }
let random () =
  { F.authorization_suspended_or_revoked = coin ();
    interception_item = coin ();
    interception_technology = coin ();
    consigned_to_usg_official_use = coin ();
    subject_to_742_7 = coin ();
    mt_part_of_vehicle_or_replacement_quantities = coin ();
    mt_one_for_one_replacement = coin ();
    license_required_by_limited_sanction = coin ();
    listed_in_part_746 = coin ();
    infrared_or_image_intensifier_technology = coin ();
    associated_3d_3e_software_or_technology = coin ();
    a9_ii_other_listed_item = coin ();
    recipient_headquarters = places ();
    subject_to_742_11 = coin ();
    shipped_from = places ();
    manufactured_in = places ();
    item_specific_0y521_exception = coin ();
    contract_600_series_mde_value = value ();
    usg_end_user = coin ();
    party_on_unverified_list = coin ();
    hk_import_license_or_statement = coin ();
    hk_export_license_or_statement = coin ();
    usml_i_h_2_defense_article = coin ();
    eligible_for_740_24 = coin ();
    firearms_value = value ();
    to_usg_personnel_or_agencies = coin ();
    nato_agency_official_use = coin ();
    uae_parties_approved_for_sta = coin ();
    a27_technology_for_listed_commodities = coin ();
    exclusive_jurisdiction_of_other_agency = coin ();
    bis_notice_required_not_submitted = coin () }

(* The answer to one fact in [r], put into [x]. A new fact does not compile
   until it is added here. *)
let set (r : F.t) (x : F.t) : M.Fact.t -> F.t = function
  | AuthorizationSuspendedOrRevoked -> { x with authorization_suspended_or_revoked = r.authorization_suspended_or_revoked }
  | InterceptionItem -> { x with interception_item = r.interception_item }
  | InterceptionTechnology -> { x with interception_technology = r.interception_technology }
  | ConsignedToUsgOfficialUse -> { x with consigned_to_usg_official_use = r.consigned_to_usg_official_use }
  | SubjectTo7427 -> { x with subject_to_742_7 = r.subject_to_742_7 }
  | MtPartOfVehicleOrReplacementQuantities -> { x with mt_part_of_vehicle_or_replacement_quantities = r.mt_part_of_vehicle_or_replacement_quantities }
  | MtOneForOneReplacement -> { x with mt_one_for_one_replacement = r.mt_one_for_one_replacement }
  | LicenseRequiredByLimitedSanction -> { x with license_required_by_limited_sanction = r.license_required_by_limited_sanction }
  | ListedInPart746 -> { x with listed_in_part_746 = r.listed_in_part_746 }
  | InfraredOrImageIntensifierTechnology -> { x with infrared_or_image_intensifier_technology = r.infrared_or_image_intensifier_technology }
  | Associated3d3eSoftwareOrTechnology -> { x with associated_3d_3e_software_or_technology = r.associated_3d_3e_software_or_technology }
  | A9IiOtherListedItem -> { x with a9_ii_other_listed_item = r.a9_ii_other_listed_item }
  | RecipientHeadquarters -> { x with recipient_headquarters = r.recipient_headquarters }
  | SubjectTo74211 -> { x with subject_to_742_11 = r.subject_to_742_11 }
  | ShippedFrom -> { x with shipped_from = r.shipped_from }
  | ManufacturedIn -> { x with manufactured_in = r.manufactured_in }
  | ItemSpecific0y521Exception -> { x with item_specific_0y521_exception = r.item_specific_0y521_exception }
  | Contract600SeriesMdeValue -> { x with contract_600_series_mde_value = r.contract_600_series_mde_value }
  | UsgEndUser -> { x with usg_end_user = r.usg_end_user }
  | PartyOnUnverifiedList -> { x with party_on_unverified_list = r.party_on_unverified_list }
  | HkImportLicenseOrStatement -> { x with hk_import_license_or_statement = r.hk_import_license_or_statement }
  | HkExportLicenseOrStatement -> { x with hk_export_license_or_statement = r.hk_export_license_or_statement }
  | UsmlIH2DefenseArticle -> { x with usml_i_h_2_defense_article = r.usml_i_h_2_defense_article }
  | EligibleFor74024 -> { x with eligible_for_740_24 = r.eligible_for_740_24 }
  | FirearmsValue -> { x with firearms_value = r.firearms_value }
  | ToUsgPersonnelOrAgencies -> { x with to_usg_personnel_or_agencies = r.to_usg_personnel_or_agencies }
  | NatoAgencyOfficialUse -> { x with nato_agency_official_use = r.nato_agency_official_use }
  | UaePartiesApprovedForSta -> { x with uae_parties_approved_for_sta = r.uae_parties_approved_for_sta }
  | A27TechnologyForListedCommodities -> { x with a27_technology_for_listed_commodities = r.a27_technology_for_listed_commodities }
  | ExclusiveJurisdictionOfOtherAgency -> { x with exclusive_jurisdiction_of_other_agency = r.exclusive_jurisdiction_of_other_agency }
  | BisNoticeRequiredNotSubmitted -> { x with bis_notice_required_not_submitted = r.bis_notice_required_not_submitted }

let columns () =
  Array.of_list
    (List.filter (fun _ -> below 3 = 0) (Array.to_list (Array.map fst Pools.columns)))

type circumstances = {
  provision : M.Provision.t; item : T.Classification.t; destination : G.t;
  activity : A.t }

let run c columns facts =
  (M.restrictions_on_license_exceptions
     { M.RestrictionsOnLicenseExceptions_in.provision_in = c.provision;
       classification_in = c.item; columns_in = columns;
       destination_in = c.destination; activity_in = c.activity; facts_in = facts })
    .restrictions
let listed c =
  (M.facts_that_matter
     { M.FactsThatMatter_in.provision_in = c.provision; classification_in = c.item;
       destination_in = c.destination; activity_in = c.activity }).facts

let name pool x = List.assoc x (Array.to_list pool)
let describe c =
  let steps =
    Array.map (function
      | M.CfrStep.Lo k -> "Lo" ^ Z.to_string k | Ar k -> "Ar" ^ Z.to_string k
      | Ro k -> "Ro" ^ Z.to_string k | Up k -> "Up" ^ Z.to_string k
      | NoteTo k -> "Note" ^ Z.to_string k) c.provision.paragraph in
  Printf.sprintf "740.%s %s, %s to %s, %s" (Z.to_string c.provision.section)
    (String.concat " " (Array.to_list steps))
    (match c.item with
     | Ear99 -> "EAR99"
     | Ccl e ->
       Z.to_string e.category
       ^ (match e.product_group with A -> "A" | B -> "B" | C -> "C" | D -> "D" | E -> "E")
       ^ Printf.sprintf "%03d (%d more steps)" (Z.to_int e.entry_number)
           (Array.length e.paragraph))
    (name Pools.countries c.destination)
    (match c.activity with Export -> "export" | Reexport -> "reexport" | TransferInCountry -> "transfer")

let failures = Hashtbl.create 16
let fail kind what c =
  let key = kind ^ ": " ^ what in
  if not (Hashtbl.mem failures key) then Hashtbl.replace failures key (describe c)

let applies r restrictions = Array.mem r restrictions

let check_nothing_missing c list =
  let columns = columns () and a = random () in
  let expected = run c columns a in
  (* Listed for no restriction: change them all in one run. *)
  let listed_at_all f = Array.exists (fun (p : M.FactForRestriction.t) -> p.fact = f) list in
  let vary other keep =
    Array.fold_left (fun x (f, _) -> if keep f then set a x f else x) other
      Pools.facts_740_2 in
  List.iter (fun other ->
    if run c columns (vary other listed_at_all) <> expected then
      fail "MISSING" "a fact listed for no restriction" c;
    (* Then each restriction against the facts listed for the others. *)
    if Array.length list > 0 then begin
      let r = pick (Array.map fst Pools.restrictions) in
      let listed_for f =
        Array.exists (fun (p : M.FactForRestriction.t) -> p.fact = f && p.restriction = r) list in
      if applies r (run c columns (vary other listed_for)) <> applies r expected then
        fail "MISSING" ("a fact for " ^ name Pools.restrictions r) c
    end)
    [ random (); blank ]

let tries = 60000
let check_nothing_extra c =
  Array.iter (fun (p : M.FactForRestriction.t) ->
    let rec witness k =
      k > 0
      && (let columns = columns () and a = random () in
          applies p.restriction (run c columns a)
          <> applies p.restriction (run c columns (set (random ()) a p.fact))
          || witness (k - 1)) in
    if not (witness tries) then
      fail "EXTRA"
        (name Pools.facts_740_2 p.fact ^ " for " ^ name Pools.restrictions p.restriction) c)
    (listed c)

let activities = A.[| Export; Reexport; TransferInCountry |]

let () =
  let arg k d = if Array.length Sys.argv > k then int_of_string Sys.argv.(k) else d in
  let draws = arg 1 3 and extra = arg 2 2000 in
  let count = ref 0 in
  let seen = Hashtbl.create 64 in
  let check c =
    incr count;
    let list = listed c in
    check_nothing_missing c list;
    if List.length (List.sort_uniq compare (Array.to_list list)) <> Array.length list
    then fail "TWICE" "a fact for one restriction" c;
    Array.iter (fun p -> if not (Hashtbl.mem seen p) then Hashtbl.replace seen p c) list in
  Array.iter (fun item ->
    Array.iter (fun activity ->
      Array.iter (fun destination ->
        for _ = 1 to draws do
          check { provision = pick provisions; item; destination; activity }
        done) countries;
      Array.iter (fun provision ->
        Array.iter (fun destination -> check { provision; item; destination; activity })
          telling) provisions)
      activities) items;
  Hashtbl.iter (fun _ c -> check_nothing_extra c) seen;
  for _ = 1 to extra do
    check_nothing_extra
      { provision = pick provisions; item = pick items;
        destination = pick (if coin () then telling else countries);
        activity = pick activities }
  done;
  Array.iter (fun (f, nm) ->
    if not (Hashtbl.fold (fun (p : M.FactForRestriction.t) _ y -> y || p.fact = f) seen false)
    then Hashtbl.replace failures ("NEVER LISTED: " ^ nm) "in any circumstances")
    Pools.facts_740_2;
  Printf.printf
    "§ 740.2: %d items, %d provisions, %d countries: %d circumstances; %d pairs of restriction and fact listed; %d more circumstances for listed facts.\n"
    (Array.length items) (Array.length provisions) (Array.length countries) !count
    (Hashtbl.length seen) extra;
  Hashtbl.iter (fun k c -> Printf.printf "%s (%s)\n" k c) failures;
  if Hashtbl.length failures > 0 then exit 1;
  print_endline "Facts that matter, § 740.2: nothing missing, nothing extra."
