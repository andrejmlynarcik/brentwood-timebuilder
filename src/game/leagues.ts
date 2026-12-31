// The leagues a football club can climb, with the real clubs of the 2026/27 season, and the real
// fixtures of the local clubs. Pure data: no React, no map imports.
//
// Clubs checked in December 2026: the FA's club allocations for steps 5 and 6 (thefa.com), the
// clubs' own sites, essexseniorleague.co.uk, and season guides for the four top leagues.
// Fixtures: hornchurchfc.com, fanbanter.co.uk (Billericay Town), brentwoodtownfc.co.uk,
// essexseniorleague.co.uk (Romford and Hutton) and haroldwoodathleticfc.com, whose list ends in
// January. Friendly and cup matches are left out.

import { BRATISLAVA_LEAGUES } from "./bratislava/leagues";
import { LONDON_LEAGUES } from "./london/leagues";
import { ofCity } from "./city";

export interface League {
  name: string;
  clubs: string[];
}
const list = (s: string) => s.split(",").map((x) => x.trim());

/** From the top down: the first is level 1. */
const ENGLISH: League[] = [
  {
    name: "Premier League",
    clubs: list(
      "Arsenal, Aston Villa, Bournemouth, Brentford, Brighton & Hove Albion, Chelsea, Coventry City, Crystal Palace, Everton, Fulham, Hull City, Ipswich Town, Leeds United, Liverpool, Manchester City, Manchester United, Newcastle United, Nottingham Forest, Sunderland, Tottenham Hotspur",
    ),
  },
  {
    name: "Championship",
    clubs: list(
      "West Ham United, Middlesbrough, Southampton, Wolverhampton Wanderers, Burnley, Millwall, Norwich City, Sheffield United, Birmingham City, Derby County, Wrexham, West Bromwich Albion, Bristol City, Swansea City, Queens Park Rangers, Portsmouth, Cardiff City, Blackburn Rovers, Lincoln City, Bolton Wanderers, Watford, Preston North End, Charlton Athletic, Stoke City",
    ),
  },
  {
    name: "League One",
    clubs: list(
      "AFC Wimbledon, Barnsley, Blackpool, Bradford City, Bromley, Burton Albion, Cambridge United, Doncaster Rovers, Huddersfield Town, Leicester City, Leyton Orient, Luton Town, Mansfield Town, Milton Keynes Dons, Notts County, Oxford United, Peterborough United, Plymouth Argyle, Reading, Sheffield Wednesday, Stevenage, Stockport County, Wigan Athletic, Wycombe Wanderers",
    ),
  },
  {
    name: "League Two",
    clubs: list(
      "Salford City, Chesterfield, Port Vale, Barnet, Rotherham United, Grimsby Town, Bristol Rovers, York City, Northampton Town, Exeter City, Oldham Athletic, Swindon Town, Walsall, Colchester United, Crewe Alexandra, Gillingham, Rochdale, Fleetwood Town, Shrewsbury Town, Cheltenham Town, Accrington Stanley, Tranmere Rovers, Crawley Town, Newport County",
    ),
  },
  {
    name: "National League",
    clubs: list(
      "Hornchurch, Kidderminster Harriers, Barrow, Carlisle United, Woking, Boston United, Forest Green Rovers, FC Halifax Town, Worthing, Scunthorpe United, Altrincham, Aldershot Town, Harrogate Town, Eastleigh, Hartlepool United, Yeovil Town, AFC Fylde, Tamworth, Wealdstone, Sutton United, Solihull Moors, Gateshead, Southend United, Boreham Wood",
    ),
  },
  {
    name: "National League South",
    clubs: list(
      "Billericay Town, AFC Totton, Braintree Town, Chelmsford City, Chesham United, Dagenham & Redbridge, Dorking Wanderers, Dover Athletic, Ebbsfleet United, Farnborough, Farnham Town, Folkestone Invicta, Hampton & Richmond Borough, Hemel Hempstead Town, Horsham, Maidenhead United, Maidstone United, Salisbury, Slough Town, Torquay United, Tonbridge Angels, Truro City, Walton & Hersham, Weston-super-Mare",
    ),
  },
  {
    name: "Isthmian Premier Division",
    clubs: list(
      "Brentwood Town, AFC Whyteleafe, Aveley, Burgess Hill Town, Carshalton Athletic, Chatham Town, Cheshunt, Cray Wanderers, Dartford, Dulwich Hamlet, Eastbourne Borough, Enfield Town, Leatherhead, Lewes, Maldon & Tiptree, Ramsgate, St Albans City, Stanway Rovers, Three Bridges, Welling United, Whitehawk, Wingate & Finchley",
    ),
  },
  {
    name: "Isthmian North Division",
    clubs: list(
      "AFC Sudbury, Bowers & Pitsea, Brightlingsea Regent, Buckhurst Hill, Cambridge City, Canvey Island, Concord Rangers, Fakenham Town, Felixstowe & Walton United, Gorleston, Grays Athletic, Hashtag United, Little Oakley, Lowestoft Town, Mulbarton Wanderers, Newmarket Town, Redbridge, Takeley, Tilbury, Walthamstow, Witham Town, Wroxham",
    ),
  },
  {
    name: "Essex Senior League",
    clubs: list(
      "Romford, Hutton, Barking, Basildon United, Benfleet, Clapton Community, Frenford, Great Wakering Rovers, Hackney Wick, Halstead Town, Harwich & Parkeston, Heybridge Swifts, Hullbridge Sports, Ilford, Saffron Walden Town, SOUL Tower Hamlets, Sporting Bengal United, West Essex, White Ensign, Woodford Town",
    ),
  },
  {
    name: "Eastern Senior League",
    clubs: list(
      "AS London, Athletic Newham, Basildon Town, Brimsdown, Burnham Ramblers, Cannons Wood, Coggeshall Town, Dunmow Town, East Thurrock Community, Enfield Borough, FC Baresi, Hertford Heath, Hoddesdon Town, London Fennecs, London Harts United, Lymore Gardens, May & Baker EC, Newbury Forest, NW London, Rayleigh Town, Southend Manor, Stansted",
    ),
  },
  {
    name: "Essex Olympian Premier Division",
    clubs: list(
      "Harold Hill, Shenfield Association, Harold Wood Athletic, Bishop's Stortford Swifts, Old Chelmsfordians, ACD United, Leigh Ramblers, Catholic United, Barnston, Old Southendian, Wakering Sports, Hutton Reserves, Canning Town, Corinthians, Sungate, Hashtag United U23",
    ),
  },
  {
    // The clubs are real, but the league is the game's own: the smallest clubs play in several.
    name: "Local league",
    clubs: list(
      "Herongate Athletic, Emerson & Upminster, Ongar Town, Brentwood Athletic, Ramsden Scotia, Stock United, Galleywood, Epping Town, Great Baddow, Springfield, Broomfield, Runwell Sports",
    ),
  },
];

export const LEAGUES = ofCity({ brentwood: ENGLISH, bratislava: BRATISLAVA_LEAGUES, london: LONDON_LEAGUES });

/** The season the clubs and fixtures below are from. */
export const REAL_SEASON = "2026/27";

export interface RealFixture {
  date: string;
  home: boolean;
  against: string;
}
const read = (s: string): RealFixture[] =>
  s
    .trim()
    .split("\n")
    .map((line) => {
      const [day, month, side, ...name] = line.trim().split(" ");
      return { date: `${day} ${month}`, home: side === "H", against: name.join(" ") };
    });

/** Each club's league matches in the order they are played. */
export const REAL_FIXTURES: Record<string, RealFixture[]> = {
  Hornchurch: read(`
    8 Aug H Kidderminster Harriers
    15 Aug A Barrow
    22 Aug A Carlisle United
    28 Aug H Woking
    31 Aug A Boston United
    5 Sep H Forest Green Rovers
    12 Sep A FC Halifax Town
    15 Sep A Worthing
    19 Sep H Scunthorpe United
    26 Sep A Altrincham
    29 Sep H Aldershot Town
    3 Oct A Harrogate Town
    10 Oct H Eastleigh
    24 Oct A Hartlepool United
    27 Oct H Yeovil Town
    30 Oct A AFC Fylde
    14 Nov H Tamworth
    21 Nov A Wealdstone
    24 Nov H Sutton United
    28 Nov H Solihull Moors
    5 Dec A Gateshead
    8 Dec A Eastleigh
    19 Dec H Harrogate Town
    26 Dec A Southend United
    28 Dec H Boreham Wood
    2 Jan H Hartlepool United
    9 Jan A Yeovil Town
    23 Jan H Barrow
    26 Jan A Sutton United
    30 Jan A Kidderminster Harriers
    6 Feb H Wealdstone
    13 Feb H Altrincham
    17 Feb A Aldershot Town
    20 Feb A Scunthorpe United
    24 Feb H Worthing
    27 Feb H Carlisle United
    6 Mar A Woking
    9 Mar H Boston United
    13 Mar A Forest Green Rovers
    20 Mar H FC Halifax Town
    26 Mar A Boreham Wood
    29 Mar H Southend United
    3 Apr H AFC Fylde
    10 Apr A Tamworth
    17 Apr H Gateshead
    24 Apr A Solihull Moors`),
  "Billericay Town": read(`
    8 Aug H Dover Athletic
    15 Aug A AFC Totton
    22 Aug A Farnham Town
    29 Aug H Tonbridge Angels
    31 Aug A Salisbury
    5 Sep H Dorking Wanderers
    8 Sep A Chesham United
    12 Sep A Maidenhead United
    15 Sep H Braintree Town
    26 Sep H Torquay United
    10 Oct H Farnborough
    27 Oct H Hampton & Richmond Borough
    31 Oct H Hemel Hempstead Town
    7 Nov A Dagenham & Redbridge
    17 Nov A Truro City
    21 Nov H Slough Town
    24 Nov A Ebbsfleet United
    28 Nov H Horsham
    5 Dec A Walton & Hersham
    15 Dec A Weston-super-Mare
    19 Dec H AFC Totton
    26 Dec A Maidstone United
    28 Dec H Chelmsford City
    2 Jan H Folkestone Invicta
    9 Jan A Farnborough
    19 Jan A Dover Athletic
    23 Jan H Maidenhead United
    26 Jan H Ebbsfleet United
    30 Jan A Slough Town
    6 Feb H Dagenham & Redbridge
    9 Feb A Torquay United
    13 Feb A Hemel Hempstead Town
    16 Feb A Hampton & Richmond Borough
    20 Feb H Weston-super-Mare
    23 Feb H Chesham United
    27 Feb A Tonbridge Angels
    6 Mar H Farnham Town
    9 Mar A Braintree Town
    13 Mar A Dorking Wanderers
    20 Mar H Salisbury
    26 Mar A Chelmsford City
    29 Mar H Maidstone United
    3 Apr A Folkestone Invicta
    10 Apr H Truro City
    17 Apr H Walton & Hersham
    24 Apr A Horsham`),
  "Brentwood Town": read(`
    8 Aug H Burgess Hill Town
    11 Aug A Dartford
    15 Aug A Eastbourne Borough
    22 Aug H Enfield Town
    29 Aug A Carshalton Athletic
    31 Aug H Maldon & Tiptree
    12 Sep A Dulwich Hamlet
    15 Sep H Stanway Rovers
    19 Sep A AFC Whyteleafe
    3 Oct H Cheshunt
    6 Oct A St Albans City
    10 Oct A Chatham Town
    17 Oct H Leatherhead
    20 Oct H Dartford
    24 Oct A Burgess Hill Town
    31 Oct H Cray Wanderers
    7 Nov A Three Bridges
    14 Nov H Ramsgate
    21 Nov A Wingate & Finchley
    28 Nov H Whitehawk
    5 Dec A Lewes
    12 Dec H Carshalton Athletic
    19 Dec A Welling United
    28 Dec H Aveley
    2 Jan A Maldon & Tiptree
    9 Jan A Cray Wanderers
    16 Jan H Three Bridges
    23 Jan A Ramsgate
    30 Jan H Wingate & Finchley
    6 Feb A Stanway Rovers
    9 Feb H St Albans City
    13 Feb H AFC Whyteleafe
    20 Feb A Cheshunt
    27 Feb A Whitehawk
    6 Mar H Lewes
    13 Mar H Dulwich Hamlet
    20 Mar A Enfield Town
    27 Mar H Welling United
    29 Mar A Aveley
    3 Apr H Eastbourne Borough
    10 Apr H Chatham Town
    17 Apr A Leatherhead`),
  Romford: read(`
    1 Aug A Basildon United
    11 Aug H Woodford Town
    29 Aug H Benfleet
    19 Sep H Great Wakering Rovers
    29 Sep A Halstead Town
    3 Oct H SOUL Tower Hamlets
    7 Oct A Benfleet
    13 Oct H Basildon United
    17 Oct H Clapton Community
    21 Oct H Hullbridge Sports
    24 Oct A Ilford
    31 Oct H Hutton
    3 Nov A Heybridge Swifts
    7 Nov A Hackney Wick
    14 Nov H Frenford
    18 Nov A Woodford Town
    21 Nov A West Essex
    28 Nov A Hullbridge Sports
    5 Dec H Harwich & Parkeston
    8 Dec A Saffron Walden Town
    12 Dec H Heybridge Swifts
    19 Dec A Great Wakering Rovers
    26 Dec H Barking
    9 Jan H Halstead Town
    16 Jan A Sporting Bengal United
    23 Jan A Frenford
    30 Jan H West Essex
    6 Feb A SOUL Tower Hamlets
    13 Feb A White Ensign
    20 Feb H Hackney Wick
    27 Feb A Hutton
    6 Mar H White Ensign
    13 Mar A Harwich & Parkeston
    20 Mar H Sporting Bengal United
    27 Mar A Barking
    3 Apr H Saffron Walden Town
    10 Apr A Clapton Community
    17 Apr H Ilford`),
  Hutton: read(`
    1 Aug A Harwich & Parkeston
    29 Aug A Clapton Community
    8 Sep A Frenford
    18 Sep H Barking
    22 Sep A West Essex
    3 Oct H Saffron Walden Town
    7 Oct H Clapton Community
    9 Oct A Woodford Town
    17 Oct H Halstead Town
    24 Oct H Heybridge Swifts
    28 Oct H Harwich & Parkeston
    31 Oct A Romford
    4 Nov A SOUL Tower Hamlets
    7 Nov H Sporting Bengal United
    18 Nov H Hullbridge Sports
    21 Nov A Ilford
    24 Nov A Great Wakering Rovers
    2 Dec H Hackney Wick
    5 Dec H West Essex
    12 Dec A Hullbridge Sports
    19 Dec A Barking
    23 Dec A White Ensign
    26 Dec H Basildon United
    9 Jan H SOUL Tower Hamlets
    16 Jan H Benfleet
    23 Jan A Hackney Wick
    30 Jan H Ilford
    6 Feb A Saffron Walden Town
    13 Feb H Woodford Town
    20 Feb A Sporting Bengal United
    27 Feb H Romford
    6 Mar A Benfleet
    13 Mar H Great Wakering Rovers
    19 Mar H White Ensign
    27 Mar A Basildon United
    3 Apr H Frenford
    10 Apr A Halstead Town
    17 Apr A Heybridge Swifts`),
  // The league has not set the dates of its other matches yet: the game puts them at the end.
  "Harold Wood Athletic": read(`
    8 Aug H Barnston
    15 Aug A Catholic United
    22 Aug H Old Southendian
    29 Aug H Old Chelmsfordians
    5 Sep H Leigh Ramblers
    12 Sep A Hutton Reserves
    19 Sep H Harold Hill
    26 Sep H Sungate
    3 Oct H Wakering Sports
    17 Oct A ACD United
    24 Oct H Catholic United
    31 Oct A Corinthians
    14 Nov H Hutton Reserves
    5 Dec A Shenfield Association
    12 Dec A Canning Town
    19 Dec H ACD United
    9 Jan A Wakering Sports
    16 Jan H Corinthians`),
};
