# Invoice extractor comparison

**Date:** 2026-04-15T13:22:53.822Z  
**PDF:** invoice-0-4.pdf

## Summary

| Method | Status | Latency |
|---|---|---|
| pypdf | ✅ Success | 13662 ms |
| docling | ✅ Success | 33561 ms |
| langExtract | ✅ Success | 65503 ms |

## Raw responses

### pypdf
```json
{
  "customer": {
    "name": "Roger Bigot",
    "address": {
      "streetAddress": "4 Rue des Cites",
      "city": "Aubervilliers",
      "state": "Seine-Saint-Denis",
      "postalCode": "93300",
      "country": "France"
    },
    "email": null,
    "phone": "+33 148 340990"
  },
  "lineItems": [
    {
      "title": "Dextromethorphan polistirex",
      "description": "Dextromethorphan polistirex BPXPN -00057",
      "quantity": 10,
      "unitPrice": 12.45,
      "total": 124.5,
      "room": null
    },
    {
      "title": "Venlafaxine Hydrochloride",
      "description": "Venlafaxine Hydrochloride BPXPN -00012",
      "quantity": 25,
      "unitPrice": 16,
      "total": 400,
      "room": null
    },
    {
      "title": "Metoclopramide Hydrochloride",
      "description": "Metoclopramide Hydrochloride (BPXPO -00537) BPXPN -00002",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Avobenzone, octinoxate",
      "description": "Avobenzone, octinoxate (BPXPO -00538) BPXPN -00027",
      "quantity": 10,
      "unitPrice": 4.45,
      "total": 44.5,
      "room": null
    },
    {
      "title": "Verapamil hydrochloride",
      "description": "Verapamil hydrochloride BPXPN -00066",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Tiagabine hydrochloride",
      "description": "Tiagabine hydrochloride BPXPN -00017",
      "quantity": 15,
      "unitPrice": 10.25,
      "total": 153.75,
      "room": null
    },
    {
      "title": "Ziprasidone hydrochloride",
      "description": "Ziprasidone hydrochloride (BPXPO -00537) BPXPN -00044",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Risperidone",
      "description": "Risperidone BPXPN -00023",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Metoprolol succinate",
      "description": "Metoprolol succinate BPXPN -00067",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Acetaminophen",
      "description": "Acetaminophen BPXPN -00045",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Sorafenib",
      "description": "Sorafenib BPXPN -00018",
      "quantity": 15,
      "unitPrice": 16,
      "total": 240,
      "room": null
    },
    {
      "title": "Telmisartan",
      "description": "Telmisartan BPXPN -00022",
      "quantity": 15,
      "unitPrice": 9.99,
      "total": 149.85,
      "room": null
    },
    {
      "title": "Famotidine",
      "description": "Famotidine BPXPN -00068",
      "quantity": 15,
      "unitPrice": 4.45,
      "total": 66.75,
      "room": null
    },
    {
      "title": "Methylphenidate Hydrochloride",
      "description": "Methylphenidate Hydrochloride BPXPN -00005",
      "quantity": 15,
      "unitPrice": 7.89,
      "total": 118.35,
      "room": null
    },
    {
      "title": "Ibuprofen",
      "description": "Ibuprofen (BPXPO -00538) BPXPN -00052",
      "quantity": 100,
      "unitPrice": 0.99,
      "total": 99,
      "room": null
    },
    {
      "title": "Metformin Hydrochloride",
      "description": "Metformin Hydrochloride (BPXPO -00538) BPXPN -00046",
      "quantity": 15,
      "unitPrice": 2.15,
      "total": 32.25,
      "room": null
    },
    {
      "title": "Avobenzone, Octisalate and Octocrylene",
      "description": "Avobenzone, Octisalate and Octocrylene BPXPN -00069",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Carisoprodol",
      "description": "Carisoprodol BPXPN -00070",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium BPXPN -00047",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Pentazocine Hydrochloride and Naloxone Hydrochloride",
      "description": "Pentazocine Hydrochloride and Naloxone Hydrochloride BPXPN -00051",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Omeprazole",
      "description": "Omeprazole BPXPN -00071",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium BPXPN -00019",
      "quantity": 25,
      "unitPrice": 4.45,
      "total": 111.25,
      "room": null
    },
    {
      "title": "Saline",
      "description": "Saline BPXPN -00048",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Titanium dioxide",
      "description": "Titanium dioxide BPXPN -00021",
      "quantity": 25,
      "unitPrice": 10.25,
      "total": 256.25,
      "room": null
    },
    {
      "title": "Bicalutamide",
      "description": "Bicalutamide (BPXPO -00538) BPXPN -00049",
      "quantity": 25,
      "unitPrice": 2.15,
      "total": 53.75,
      "room": null
    },
    {
      "title": "Ampicillin sodium",
      "description": "Ampicillin sodium BPXPN -00050",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Octinoxate, Titanium Dioxide, Octisalate",
      "description": "Octinoxate, Titanium Dioxide, Octisalate BPXPN -00004",
      "quantity": 15,
      "unitPrice": 12.45,
      "total": 186.75,
      "room": null
    },
    {
      "title": "Cavia porcellus hair and cavia porcellus skin",
      "description": "Cavia porcellus hair and cavia porcellus skin BPXPN -00020",
      "quantity": 25,
      "unitPrice": 12.45,
      "total": 311.25,
      "room": null
    }
  ],
  "summary": {
    "subtotal": 5964.5,
    "discount": null,
    "tax": 596.45,
    "grandTotal": 6610.95,
    "balanceDue": null,
    "purchaseDate": "05/23/2021"
  },
  "merchant": {
    "name": "Bioplex",
    "address": {
      "streetAddress": "5 Rue Bader",
      "city": "Narbonne",
      "state": "Aude",
      "postalCode": "11100",
      "country": "France"
    }
  },
  "extractionMethod": "text"
}
```

### docling
```json
{
  "customer": {
    "name": "Roger Bigot bonbono",
    "address": {
      "streetAddress": "4 Rue des Cites",
      "city": "Aubervilliers",
      "state": "Seine-Saint-Denis",
      "postalCode": "93300",
      "country": null
    },
    "email": null,
    "phone": "+33 148 340990"
  },
  "lineItems": [
    {
      "title": "Dextromethorphan polistirex",
      "description": "Dextromethorphan polistirex BPXPN-00057",
      "quantity": 10,
      "unitPrice": 12.45,
      "total": 124.5,
      "room": null
    },
    {
      "title": "Venlafaxine Hydrochloride",
      "description": "Venlafaxine Hydrochloride BPXPN-00012",
      "quantity": 25,
      "unitPrice": 16,
      "total": 400,
      "room": null
    },
    {
      "title": "Metoclopramide Hydrochloride",
      "description": "Metoclopramide Hydrochloride (BPXPO-00537) BPXPN-00002",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Avobenzone, octinoxate",
      "description": "Avobenzone, octinoxate (BPXPO-00538) BPXPN-00027",
      "quantity": 10,
      "unitPrice": 4.45,
      "total": 44.5,
      "room": null
    },
    {
      "title": "Verapamil hydrochloride",
      "description": "Verapamil hydrochloride BPXPN-00066",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Tiagabine hydrochloride",
      "description": "Tiagabine hydrochloride BPXPN-00017",
      "quantity": 15,
      "unitPrice": 10.25,
      "total": 153.75,
      "room": null
    },
    {
      "title": "Ziprasidone hydrochloride",
      "description": "Ziprasidone hydrochloride (BPXPO-00537) BPXPN-00044",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Risperidone",
      "description": "Risperidone BPXPN-00023",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Metoprolol succinate",
      "description": "Metoprolol succinate BPXPN-00067",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Acetaminophen",
      "description": "Acetaminophen BPXPN-00045",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Sorafenib",
      "description": "Sorafenib BPXPN-00018",
      "quantity": 15,
      "unitPrice": 16,
      "total": 240,
      "room": null
    },
    {
      "title": "Telmisartan",
      "description": "Telmisartan BPXPN-00022",
      "quantity": 15,
      "unitPrice": 9.99,
      "total": 149.85,
      "room": null
    },
    {
      "title": "Famotidine",
      "description": "Famotidine BPXPN-00068",
      "quantity": 15,
      "unitPrice": 4.45,
      "total": 66.75,
      "room": null
    },
    {
      "title": "Methylphenidate Hydrochloride",
      "description": "Methylphenidate Hydrochloride BPXPN-00005",
      "quantity": 15,
      "unitPrice": 7.89,
      "total": 118.35,
      "room": null
    },
    {
      "title": "Ibuprofen",
      "description": "Ibuprofen (BPXPO-00538)",
      "quantity": 100,
      "unitPrice": 0.99,
      "total": 99,
      "room": null
    },
    {
      "title": "Metformin Hydrochloride",
      "description": "Metformin Hydrochloride (BPXPO-00538) BPXPN-00046",
      "quantity": 15,
      "unitPrice": 2.15,
      "total": 32.25,
      "room": null
    },
    {
      "title": "Avobenzone, Octisalate and Octocrylene",
      "description": "Avobenzone, Octisalate and Octocrylene BPXPN-00069",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Carisoprodol",
      "description": "Carisoprodol BPXPN-00070",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium BPXPN-00047",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Pentazocine Hydrochloride and Naloxone Hydrochloride",
      "description": "Pentazocine Hydrochloride and Naloxone Hydrochloride BPXPN-00051",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Omeprazole",
      "description": "Omeprazole BPXPN-00071",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium BPXPN-00019",
      "quantity": 25,
      "unitPrice": 4.45,
      "total": 111.25,
      "room": null
    },
    {
      "title": "Saline",
      "description": "Saline BPXPN-00048",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Titanium dioxide",
      "description": "Titanium dioxide BPXPN-00021",
      "quantity": 25,
      "unitPrice": 10.25,
      "total": 256.25,
      "room": null
    },
    {
      "title": "Bicalutamide",
      "description": "Bicalutamide (BPXPO-00538) BPXPN-00049",
      "quantity": 25,
      "unitPrice": 2.15,
      "total": 53.75,
      "room": null
    },
    {
      "title": "Ampicillin sodium",
      "description": "Ampicillin sodium BPXPN-00050",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Octinoxate, Titanium Dioxide, Octisalate",
      "description": "Octinoxate, Titanium Dioxide, Octisalate BPXPN-00004",
      "quantity": 15,
      "unitPrice": 12.45,
      "total": 186.75,
      "room": null
    },
    {
      "title": "Cavia porcellus hair and cavia porcellus skin",
      "description": "Cavia porcellus hair and cavia porcellus skin BPXPN-00020",
      "quantity": 25,
      "unitPrice": 12.45,
      "total": 311.25,
      "room": null
    }
  ],
  "summary": {
    "subtotal": 5964.5,
    "discount": null,
    "tax": 596.45,
    "grandTotal": 6610.95,
    "balanceDue": 6610.95,
    "purchaseDate": "05/23/2021"
  },
  "merchant": {
    "name": "Bioplex",
    "address": {
      "streetAddress": "5 Rue Bader",
      "city": "Narbonne",
      "state": "Aude",
      "postalCode": "11100",
      "country": null
    }
  },
  "extractionMethod": "text"
}
```

### langExtract
```json
{
  "customer": {
    "name": "Roger Bigot",
    "address": {
      "streetAddress": "4 Rue des Cites",
      "city": "Aubervilliers",
      "state": "Seine -Saint-Denis",
      "postalCode": "93300",
      "country": null
    },
    "email": null,
    "phone": "+33 148  340990"
  },
  "lineItems": [
    {
      "title": "Dextromethorphan polistirex",
      "description": "Dextromethorphan polistirex",
      "quantity": 10,
      "unitPrice": 12.45,
      "total": 124.5,
      "room": null
    },
    {
      "title": "Venlafaxine Hydrochloride",
      "description": "Venlafaxine Hydrochloride",
      "quantity": 25,
      "unitPrice": 16,
      "total": 400,
      "room": null
    },
    {
      "title": "Metoclopramide Hydrochloride",
      "description": "Metoclopramide Hydrochloride  (BPXPO -00537)",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Avobenzone, octinoxate",
      "description": "Avobenzone, octinoxate  (BPXPO -00538)",
      "quantity": 10,
      "unitPrice": 4.45,
      "total": 44.5,
      "room": null
    },
    {
      "title": "Verapamil hydrochloride",
      "description": "Verapamil hydrochloride",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Tiagabine hydrochloride",
      "description": "Tiagabine hydrochloride",
      "quantity": 15,
      "unitPrice": 10.25,
      "total": 153.75,
      "room": null
    },
    {
      "title": "Ziprasidone hydrochloride",
      "description": "Ziprasidone hydrochloride  (BPXPO -00537)",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Risperidone",
      "description": "Risperidone",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Metoprolol succinate",
      "description": "Metoprolol succinate",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Acetaminophen",
      "description": "Acetaminophen",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Sorafenib",
      "description": "Sorafenib",
      "quantity": 15,
      "unitPrice": 16,
      "total": 240,
      "room": null
    },
    {
      "title": "Telmisartan",
      "description": "Telmisartan",
      "quantity": 15,
      "unitPrice": 9.99,
      "total": 149.85,
      "room": null
    },
    {
      "title": "Famotidine",
      "description": "Famotidine",
      "quantity": 15,
      "unitPrice": 4.45,
      "total": 66.75,
      "room": null
    },
    {
      "title": "Methylphenidate Hydrochloride",
      "description": "Methylphenidate Hydrochloride",
      "quantity": 15,
      "unitPrice": 7.89,
      "total": 118.35,
      "room": null
    },
    {
      "title": "Ibuprofen",
      "description": "Ibuprofen  (BPXPO -00538)",
      "quantity": 100,
      "unitPrice": 0.99,
      "total": 99,
      "room": null
    },
    {
      "title": "Metformin Hydrochloride",
      "description": "Metformin Hydrochloride  (BPXPO -00538)",
      "quantity": 15,
      "unitPrice": 2.15,
      "total": 32.25,
      "room": null
    },
    {
      "title": "Avobenzone, Octisalate and Octocrylene",
      "description": "Avobenzone, Octisalate and Octocrylene",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Carisoprodol",
      "description": "Carisoprodol",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Pentazocine Hydrochloride and Naloxone Hydrochloride",
      "description": "Pentazocine Hydrochloride and Naloxone Hydrochloride",
      "quantity": 10,
      "unitPrice": 34.99,
      "total": 349.9,
      "room": null
    },
    {
      "title": "Omeprazole",
      "description": "Omeprazole",
      "quantity": 25,
      "unitPrice": 9.99,
      "total": 249.75,
      "room": null
    },
    {
      "title": "Losartan Potassium",
      "description": "Losartan Potassium",
      "quantity": 25,
      "unitPrice": 4.45,
      "total": 111.25,
      "room": null
    },
    {
      "title": "Saline",
      "description": "Saline",
      "quantity": 10,
      "unitPrice": 7.89,
      "total": 78.9,
      "room": null
    },
    {
      "title": "Titanium dioxide",
      "description": "Titanium dioxide",
      "quantity": 25,
      "unitPrice": 10.25,
      "total": 256.25,
      "room": null
    },
    {
      "title": "Bicalutamide",
      "description": "Bicalutamide  (BPXPO -00538)",
      "quantity": 25,
      "unitPrice": 2.15,
      "total": 53.75,
      "room": null
    },
    {
      "title": "Ampicillin sodium",
      "description": "Ampicillin sodium",
      "quantity": 15,
      "unitPrice": 16.99,
      "total": 254.85,
      "room": null
    },
    {
      "title": "Octinoxate, Titanium Dioxide, Octisalate",
      "description": "Octinoxate, Titanium Dioxide, Octisalate",
      "quantity": 15,
      "unitPrice": 12.45,
      "total": 186.75,
      "room": null
    },
    {
      "title": "Cavia porcellus hair and cavia porcellus skin",
      "description": "Cavia porcellus hair and cavia porcellus skin",
      "quantity": 25,
      "unitPrice": 12.45,
      "total": 311.25,
      "room": null
    }
  ],
  "summary": {
    "subtotal": 5964.5,
    "discount": null,
    "tax": 596.45,
    "grandTotal": 6610.95,
    "balanceDue": null,
    "purchaseDate": "05/23/2021"
  },
  "merchant": {
    "name": "Bioplex",
    "address": {
      "streetAddress": "5 Rue Bader",
      "city": "Narbonne",
      "state": "Aude",
      "postalCode": "11100",
      "country": null
    }
  },
  "extractionMethod": "langextract"
}
```

## Field comparison

| Field | pypdf | docling | langExtract | Match |
|---|---|---|---|---|
| `customer.name` | Roger Bigot | Roger Bigot bonbono | Roger Bigot | ✗ |
| `customer.address.streetAddress` | 4 Rue des Cites | 4 Rue des Cites | 4 Rue des Cites | ✓ |
| `customer.address.city` | Aubervilliers | Aubervilliers | Aubervilliers | ✓ |
| `customer.address.state` | Seine-Saint-Denis | Seine-Saint-Denis | Seine -Saint-Denis | ✗ |
| `customer.address.postalCode` | 93300 | 93300 | 93300 | ✓ |
| `customer.address.country` | France |  |  | ✗ |
| `customer.email` |  |  |  | ✓ |
| `customer.phone` | +33 148 340990 | +33 148 340990 | +33 148  340990 | ✗ |
| `lineItems` | [{"title":"Dextromethorphan polistirex","description":"Dextromethorphan polistirex BPXPN -00057","quantity":10,"unitPrice":12.45,"total":124.5,"room":null},{"title":"Venlafaxine Hydrochloride","description":"Venlafaxine Hydrochloride BPXPN -00012","quantity":25,"unitPrice":16,"total":400,"room":null},{"title":"Metoclopramide Hydrochloride","description":"Metoclopramide Hydrochloride (BPXPO -00537) BPXPN -00002","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Avobenzone, octinoxate","description":"Avobenzone, octinoxate (BPXPO -00538) BPXPN -00027","quantity":10,"unitPrice":4.45,"total":44.5,"room":null},{"title":"Verapamil hydrochloride","description":"Verapamil hydrochloride BPXPN -00066","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Tiagabine hydrochloride","description":"Tiagabine hydrochloride BPXPN -00017","quantity":15,"unitPrice":10.25,"total":153.75,"room":null},{"title":"Ziprasidone hydrochloride","description":"Ziprasidone hydrochloride (BPXPO -00537) BPXPN -00044","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Risperidone","description":"Risperidone BPXPN -00023","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Metoprolol succinate","description":"Metoprolol succinate BPXPN -00067","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Acetaminophen","description":"Acetaminophen BPXPN -00045","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Sorafenib","description":"Sorafenib BPXPN -00018","quantity":15,"unitPrice":16,"total":240,"room":null},{"title":"Telmisartan","description":"Telmisartan BPXPN -00022","quantity":15,"unitPrice":9.99,"total":149.85,"room":null},{"title":"Famotidine","description":"Famotidine BPXPN -00068","quantity":15,"unitPrice":4.45,"total":66.75,"room":null},{"title":"Methylphenidate Hydrochloride","description":"Methylphenidate Hydrochloride BPXPN -00005","quantity":15,"unitPrice":7.89,"total":118.35,"room":null},{"title":"Ibuprofen","description":"Ibuprofen (BPXPO -00538) BPXPN -00052","quantity":100,"unitPrice":0.99,"total":99,"room":null},{"title":"Metformin Hydrochloride","description":"Metformin Hydrochloride (BPXPO -00538) BPXPN -00046","quantity":15,"unitPrice":2.15,"total":32.25,"room":null},{"title":"Avobenzone, Octisalate and Octocrylene","description":"Avobenzone, Octisalate and Octocrylene BPXPN -00069","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Carisoprodol","description":"Carisoprodol BPXPN -00070","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium BPXPN -00047","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Pentazocine Hydrochloride and Naloxone Hydrochloride","description":"Pentazocine Hydrochloride and Naloxone Hydrochloride BPXPN -00051","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Omeprazole","description":"Omeprazole BPXPN -00071","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium BPXPN -00019","quantity":25,"unitPrice":4.45,"total":111.25,"room":null},{"title":"Saline","description":"Saline BPXPN -00048","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Titanium dioxide","description":"Titanium dioxide BPXPN -00021","quantity":25,"unitPrice":10.25,"total":256.25,"room":null},{"title":"Bicalutamide","description":"Bicalutamide (BPXPO -00538) BPXPN -00049","quantity":25,"unitPrice":2.15,"total":53.75,"room":null},{"title":"Ampicillin sodium","description":"Ampicillin sodium BPXPN -00050","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Octinoxate, Titanium Dioxide, Octisalate","description":"Octinoxate, Titanium Dioxide, Octisalate BPXPN -00004","quantity":15,"unitPrice":12.45,"total":186.75,"room":null},{"title":"Cavia porcellus hair and cavia porcellus skin","description":"Cavia porcellus hair and cavia porcellus skin BPXPN -00020","quantity":25,"unitPrice":12.45,"total":311.25,"room":null}] | [{"title":"Dextromethorphan polistirex","description":"Dextromethorphan polistirex BPXPN-00057","quantity":10,"unitPrice":12.45,"total":124.5,"room":null},{"title":"Venlafaxine Hydrochloride","description":"Venlafaxine Hydrochloride BPXPN-00012","quantity":25,"unitPrice":16,"total":400,"room":null},{"title":"Metoclopramide Hydrochloride","description":"Metoclopramide Hydrochloride (BPXPO-00537) BPXPN-00002","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Avobenzone, octinoxate","description":"Avobenzone, octinoxate (BPXPO-00538) BPXPN-00027","quantity":10,"unitPrice":4.45,"total":44.5,"room":null},{"title":"Verapamil hydrochloride","description":"Verapamil hydrochloride BPXPN-00066","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Tiagabine hydrochloride","description":"Tiagabine hydrochloride BPXPN-00017","quantity":15,"unitPrice":10.25,"total":153.75,"room":null},{"title":"Ziprasidone hydrochloride","description":"Ziprasidone hydrochloride (BPXPO-00537) BPXPN-00044","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Risperidone","description":"Risperidone BPXPN-00023","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Metoprolol succinate","description":"Metoprolol succinate BPXPN-00067","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Acetaminophen","description":"Acetaminophen BPXPN-00045","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Sorafenib","description":"Sorafenib BPXPN-00018","quantity":15,"unitPrice":16,"total":240,"room":null},{"title":"Telmisartan","description":"Telmisartan BPXPN-00022","quantity":15,"unitPrice":9.99,"total":149.85,"room":null},{"title":"Famotidine","description":"Famotidine BPXPN-00068","quantity":15,"unitPrice":4.45,"total":66.75,"room":null},{"title":"Methylphenidate Hydrochloride","description":"Methylphenidate Hydrochloride BPXPN-00005","quantity":15,"unitPrice":7.89,"total":118.35,"room":null},{"title":"Ibuprofen","description":"Ibuprofen (BPXPO-00538)","quantity":100,"unitPrice":0.99,"total":99,"room":null},{"title":"Metformin Hydrochloride","description":"Metformin Hydrochloride (BPXPO-00538) BPXPN-00046","quantity":15,"unitPrice":2.15,"total":32.25,"room":null},{"title":"Avobenzone, Octisalate and Octocrylene","description":"Avobenzone, Octisalate and Octocrylene BPXPN-00069","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Carisoprodol","description":"Carisoprodol BPXPN-00070","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium BPXPN-00047","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Pentazocine Hydrochloride and Naloxone Hydrochloride","description":"Pentazocine Hydrochloride and Naloxone Hydrochloride BPXPN-00051","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Omeprazole","description":"Omeprazole BPXPN-00071","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium BPXPN-00019","quantity":25,"unitPrice":4.45,"total":111.25,"room":null},{"title":"Saline","description":"Saline BPXPN-00048","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Titanium dioxide","description":"Titanium dioxide BPXPN-00021","quantity":25,"unitPrice":10.25,"total":256.25,"room":null},{"title":"Bicalutamide","description":"Bicalutamide (BPXPO-00538) BPXPN-00049","quantity":25,"unitPrice":2.15,"total":53.75,"room":null},{"title":"Ampicillin sodium","description":"Ampicillin sodium BPXPN-00050","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Octinoxate, Titanium Dioxide, Octisalate","description":"Octinoxate, Titanium Dioxide, Octisalate BPXPN-00004","quantity":15,"unitPrice":12.45,"total":186.75,"room":null},{"title":"Cavia porcellus hair and cavia porcellus skin","description":"Cavia porcellus hair and cavia porcellus skin BPXPN-00020","quantity":25,"unitPrice":12.45,"total":311.25,"room":null}] | [{"title":"Dextromethorphan polistirex","description":"Dextromethorphan polistirex","quantity":10,"unitPrice":12.45,"total":124.5,"room":null},{"title":"Venlafaxine Hydrochloride","description":"Venlafaxine Hydrochloride","quantity":25,"unitPrice":16,"total":400,"room":null},{"title":"Metoclopramide Hydrochloride","description":"Metoclopramide Hydrochloride  (BPXPO -00537)","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Avobenzone, octinoxate","description":"Avobenzone, octinoxate  (BPXPO -00538)","quantity":10,"unitPrice":4.45,"total":44.5,"room":null},{"title":"Verapamil hydrochloride","description":"Verapamil hydrochloride","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Tiagabine hydrochloride","description":"Tiagabine hydrochloride","quantity":15,"unitPrice":10.25,"total":153.75,"room":null},{"title":"Ziprasidone hydrochloride","description":"Ziprasidone hydrochloride  (BPXPO -00537)","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Risperidone","description":"Risperidone","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Metoprolol succinate","description":"Metoprolol succinate","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Acetaminophen","description":"Acetaminophen","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Sorafenib","description":"Sorafenib","quantity":15,"unitPrice":16,"total":240,"room":null},{"title":"Telmisartan","description":"Telmisartan","quantity":15,"unitPrice":9.99,"total":149.85,"room":null},{"title":"Famotidine","description":"Famotidine","quantity":15,"unitPrice":4.45,"total":66.75,"room":null},{"title":"Methylphenidate Hydrochloride","description":"Methylphenidate Hydrochloride","quantity":15,"unitPrice":7.89,"total":118.35,"room":null},{"title":"Ibuprofen","description":"Ibuprofen  (BPXPO -00538)","quantity":100,"unitPrice":0.99,"total":99,"room":null},{"title":"Metformin Hydrochloride","description":"Metformin Hydrochloride  (BPXPO -00538)","quantity":15,"unitPrice":2.15,"total":32.25,"room":null},{"title":"Avobenzone, Octisalate and Octocrylene","description":"Avobenzone, Octisalate and Octocrylene","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Carisoprodol","description":"Carisoprodol","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Pentazocine Hydrochloride and Naloxone Hydrochloride","description":"Pentazocine Hydrochloride and Naloxone Hydrochloride","quantity":10,"unitPrice":34.99,"total":349.9,"room":null},{"title":"Omeprazole","description":"Omeprazole","quantity":25,"unitPrice":9.99,"total":249.75,"room":null},{"title":"Losartan Potassium","description":"Losartan Potassium","quantity":25,"unitPrice":4.45,"total":111.25,"room":null},{"title":"Saline","description":"Saline","quantity":10,"unitPrice":7.89,"total":78.9,"room":null},{"title":"Titanium dioxide","description":"Titanium dioxide","quantity":25,"unitPrice":10.25,"total":256.25,"room":null},{"title":"Bicalutamide","description":"Bicalutamide  (BPXPO -00538)","quantity":25,"unitPrice":2.15,"total":53.75,"room":null},{"title":"Ampicillin sodium","description":"Ampicillin sodium","quantity":15,"unitPrice":16.99,"total":254.85,"room":null},{"title":"Octinoxate, Titanium Dioxide, Octisalate","description":"Octinoxate, Titanium Dioxide, Octisalate","quantity":15,"unitPrice":12.45,"total":186.75,"room":null},{"title":"Cavia porcellus hair and cavia porcellus skin","description":"Cavia porcellus hair and cavia porcellus skin","quantity":25,"unitPrice":12.45,"total":311.25,"room":null}] | ✗ |
| `summary.subtotal` | 5964.5 | 5964.5 | 5964.5 | ✓ |
| `summary.discount` |  |  |  | ✓ |
| `summary.tax` | 596.45 | 596.45 | 596.45 | ✓ |
| `summary.grandTotal` | 6610.95 | 6610.95 | 6610.95 | ✓ |
| `summary.balanceDue` |  | 6610.95 |  | ✗ |
| `summary.purchaseDate` | 05/23/2021 | 05/23/2021 | 05/23/2021 | ✓ |
| `merchant.name` | Bioplex | Bioplex | Bioplex | ✓ |
| `merchant.address.streetAddress` | 5 Rue Bader | 5 Rue Bader | 5 Rue Bader | ✓ |
| `merchant.address.city` | Narbonne | Narbonne | Narbonne | ✓ |
| `merchant.address.state` | Aude | Aude | Aude | ✓ |
| `merchant.address.postalCode` | 11100 | 11100 | 11100 | ✓ |
| `merchant.address.country` | France |  |  | ✗ |
| `extractionMethod` | text | text | langextract | ✗ |
